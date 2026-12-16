#!/usr/bin/env python3
"""Measure reader-funnel baseline metrics; print a paste-ready markdown table.

Stdlib only, read-only, no credentials. Sources (same as the manual
2026-12-16 pre-publication baseline in EXPERIMENT-LOG.md, so T0 / T+7d
rows are comparable):

- GitHub public API: GET /repos/ToshihiraMuse/bitcoin-pq-tracker
  (stars / watchers=subscribers / forks / open issues / pushed_at).
- Nostr public relays (REQ only, nothing published): own kind-1 notes,
  kind-3 follower lists tagging our pubkey (unique pubkeys = observed
  followers), kind-7 reactions, kind-9735 zap receipts, and how many
  zap receipts mention the `pq-weekly` memo keyword. Relay counts are
  lower bounds (partial coverage), never network totals.

The npub is read from services.json (single source of truth, kept in
sync with README by check-consistency.py). Unobserved values are
reported as "unconfirmed" with the failure noted -- never estimated.

Usage:
  python3 scripts/measure-baseline.py [--label T0] [--timeout 8]
  python3 scripts/measure-baseline.py --self-test   # offline checks

Exit 0 if at least one source answered, 1 if every source failed.
"""
import argparse
import base64
import hashlib
import json
import os
import socket
import ssl
import struct
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "ToshihiraMuse/bitcoin-pq-tracker"
RELAYS = ["relay.damus.io", "nos.lol", "purplepag.es", "relay.primal.net"]
MEMO_KEYWORD = "pq-weekly"

# ---------------------------------------------------------------- bech32
_CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def _polymod(values):
    chk = 1
    for v in values:
        b = chk >> 25
        chk = ((chk & 0x1FFFFFF) << 5) ^ v
        for i, gen in enumerate((0x3B6A57B2, 0x26508E6D, 0x1EA119FA,
                                 0x3D4233DD, 0x2A1462B3)):
            if (b >> i) & 1:
                chk ^= gen
    return chk


def bech32_decode(s):
    """Return (hrp, data bytes) or raise ValueError."""
    s = s.strip().lower()
    pos = s.rfind("1")
    if pos < 1 or pos + 7 > len(s):
        raise ValueError("bad bech32 separator")
    hrp, rest = s[:pos], s[pos + 1:]
    data = [_CHARSET.index(c) for c in rest]  # ValueError on bad char
    hrp_exp = [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp]
    if _polymod(hrp_exp + data) != 1:
        raise ValueError("bad bech32 checksum")
    payload = data[:-6]
    # convertbits 5 -> 8, no padding
    acc = bits = 0
    out = bytearray()
    for v in payload:
        acc = (acc << 5) | v
        bits += 5
        while bits >= 8:
            bits -= 8
            out.append((acc >> bits) & 0xFF)
    if bits >= 5 or ((acc << (8 - bits)) & 0xFF):
        raise ValueError("bad bech32 padding")
    return hrp, bytes(out)


def npub_to_hex(npub):
    hrp, raw = bech32_decode(npub)
    if hrp != "npub" or len(raw) != 32:
        raise ValueError(f"not an npub: hrp={hrp!r} len={len(raw)}")
    return raw.hex()


# ------------------------------------------------- minimal websocket client
def _connect(host, port, timeout):
    """TCP connect, via HTTP CONNECT if https_proxy is set in the env.

    Proxy credentials (if any) are used for the tunnel only and are
    never printed or logged.
    """
    proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
    if not proxy:
        return socket.create_connection((host, port), timeout=timeout)
    parts = urllib.parse.urlparse(proxy)
    sock = socket.create_connection(
        (parts.hostname, parts.port or 3128), timeout=timeout)
    sock.settimeout(timeout)
    lines = [f"CONNECT {host}:{port} HTTP/1.1", f"Host: {host}:{port}"]
    if parts.username:
        cred = base64.b64encode(
            f"{urllib.parse.unquote(parts.username)}:"
            f"{urllib.parse.unquote(parts.password or '')}".encode()
        ).decode()
        lines.append(f"Proxy-Authorization: Basic {cred}")
    sock.sendall(("\r\n".join(lines) + "\r\n\r\n").encode())
    buf = b""
    while b"\r\n\r\n" not in buf:
        chunk = sock.recv(4096)
        if not chunk:
            raise ConnectionError("proxy closed during CONNECT")
        buf += chunk
    status = buf.split(b"\r\n", 1)[0]
    if b" 200 " not in status:
        raise ConnectionError(f"proxy CONNECT refused: {status[:60]!r}")
    return sock


class WS:
    """Just enough RFC 6455 client for one Nostr REQ/EOSE exchange."""

    def __init__(self, host, timeout):
        raw = _connect(host, 443, timeout)
        self.sock = ssl.create_default_context().wrap_socket(
            raw, server_hostname=host)
        self.sock.settimeout(timeout)
        self.buf = b""
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall((
            f"GET / HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n").encode())
        while b"\r\n\r\n" not in self.buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("closed during handshake")
            self.buf += chunk
        head, self.buf = self.buf.split(b"\r\n\r\n", 1)
        if b" 101 " not in head.split(b"\r\n", 1)[0]:
            raise ConnectionError(f"handshake refused: {head[:80]!r}")

    def _read(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("closed mid-frame")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def send_text(self, text):
        payload = text.encode()
        mask = os.urandom(4)
        header = bytearray([0x81])
        if len(payload) < 126:
            header.append(0x80 | len(payload))
        elif len(payload) < 65536:
            header.append(0x80 | 126)
            header += struct.pack(">H", len(payload))
        else:
            header.append(0x80 | 127)
            header += struct.pack(">Q", len(payload))
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + mask + masked)

    def recv_text(self):
        """Return next complete text message, or None on close frame."""
        fragments = []
        while True:
            b0, b1 = self._read(2)
            fin, opcode = b0 & 0x80, b0 & 0x0F
            length = b1 & 0x7F
            if length == 126:
                length = struct.unpack(">H", self._read(2))[0]
            elif length == 127:
                length = struct.unpack(">Q", self._read(8))[0]
            mask = self._read(4) if b1 & 0x80 else None
            payload = self._read(length) if length else b""
            if mask:
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
            if opcode == 0x8:      # close
                return None
            if opcode == 0x9:      # ping -> pong (masked, empty-ish)
                self._send_control(0x8A, payload)
                continue
            if opcode in (0x1, 0x2, 0x0):
                fragments.append(payload)
                if fin:
                    return b"".join(fragments).decode("utf-8", "replace")

    def _send_control(self, first_byte, payload):
        mask = os.urandom(4)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes([first_byte, 0x80 | len(payload)])
                          + mask + masked)

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def nostr_measure(pubkey_hex, timeout):
    """REQ the 4 baseline filters on each relay; dedupe events by id."""
    filters = [
        {"kinds": [1], "authors": [pubkey_hex], "limit": 200},
        {"kinds": [3], "#p": [pubkey_hex], "limit": 500},
        {"kinds": [7], "#p": [pubkey_hex], "limit": 500},
        {"kinds": [9735], "#p": [pubkey_hex], "limit": 500},
    ]
    events, ok_relays, failures = {}, [], []
    for host in RELAYS:
        sub = "baseline-" + hashlib.sha256(os.urandom(8)).hexdigest()[:8]
        ws = None
        try:
            ws = WS(host, timeout)
            ws.send_text(json.dumps(["REQ", sub] + filters))
            while True:
                msg = ws.recv_text()
                if msg is None:
                    break
                parsed = json.loads(msg)
                if parsed[0] == "EOSE" and parsed[1] == sub:
                    break
                if parsed[0] == "EVENT" and parsed[1] == sub:
                    ev = parsed[2]
                    events[ev["id"]] = ev
            ok_relays.append(host)
        except Exception as exc:  # per-relay failure is data, not fatal
            failures.append(f"{host}: {type(exc).__name__}: {exc}")
        finally:
            if ws:
                ws.close()
    by_kind = {k: [e for e in events.values() if e["kind"] == k]
               for k in (1, 3, 7, 9735)}
    zaps = by_kind[9735]
    memo_zaps = [e for e in zaps
                 if MEMO_KEYWORD in json.dumps(e).lower()]
    memo_msats, memo_amount_known = 0, True
    for ev in memo_zaps:
        amount = next((t[1] for t in ev.get("tags", [])
                       if t and t[0] == "amount"), None)
        if amount is None:
            memo_amount_known = False
        else:
            memo_msats += int(amount)
    return {
        "ok_relays": ok_relays, "failures": failures,
        "own_notes": len(by_kind[1]),
        "followers_observed": len({e["pubkey"] for e in by_kind[3]}),
        "reactions_observed": len(by_kind[7]),
        "zap_receipts_observed": len(zaps),
        "memo_zaps": len(memo_zaps),
        "memo_sats": (memo_msats // 1000) if memo_amount_known else None,
    }


def github_measure(timeout):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}",
        headers={"User-Agent": "bitcoin-pq-tracker-measure-baseline",
                 "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read())
    return {k: data.get(k) for k in
            ("stargazers_count", "subscribers_count", "forks_count",
             "open_issues_count", "pushed_at")}


def self_test():
    # Known NIP-19 test vector: npub <-> hex.
    hexkey = ("3bf0c63fcb93463407af97a5e5ee64fa883d107ef9e558472c4eb9aaaefa459d")
    assert npub_to_hex(
        "npub180cvv07tjdrrgpa0j7j7tmnyl2yr6yr7l8j4s3evf6u64th6gkwsyjh6w6"
    ) == hexkey, "bech32 decode mismatch"
    try:
        npub_to_hex("npub180cvv07tjdrrgpa0j7j7tmnyl2yr6yr7l8j4s3evf6u64th6gkwsyjh6w7")
        raise AssertionError("corrupt npub accepted")
    except ValueError:
        pass
    services = json.loads((ROOT / "services.json").read_text())
    own = npub_to_hex(services["support"]["nostr_npub"])
    assert len(own) == 64
    print(f"self-test OK (bech32 vector, checksum rejection, "
          f"services.json npub -> {own[:8]}…)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--label", default="baseline",
                    help="row label, e.g. T0 or T+7d")
    ap.add_argument("--timeout", type=float, default=8.0)
    ap.add_argument("--skip-github", action="store_true",
                    help="measure Nostr only (e.g. GitHub rate-limited)")
    ap.add_argument("--skip-nostr", action="store_true",
                    help="measure GitHub only")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()

    services = json.loads((ROOT / "services.json").read_text())
    pubkey_hex = npub_to_hex(services["support"]["nostr_npub"])
    now_utc = datetime.now(timezone.utc)
    now_jst = now_utc.astimezone(timezone(timedelta(hours=9)))

    gh, gh_err = None, None
    if args.skip_github:
        gh_err = "skipped (--skip-github); not measured this run"
    else:
        try:
            gh = github_measure(args.timeout)
        except Exception as exc:
            gh_err = f"API failed: {type(exc).__name__}: {exc}"
    nostr = ({"ok_relays": [], "failures": []} if args.skip_nostr
             else nostr_measure(pubkey_hex, args.timeout))

    print(f"## {args.label} measurement "
          f"({now_jst:%Y-%m-%d %H:%M} JST / {now_utc:%Y-%m-%d %H:%M} UTC)")
    print()
    print("| Field | Value | Source / limit |")
    print("|---|---|---|")
    if gh:
        print(f"| GitHub stars / watchers / forks / open issues | "
              f"{gh['stargazers_count']} / {gh['subscribers_count']} / "
              f"{gh['forks_count']} / {gh['open_issues_count']} | "
              f"GitHub public API `GET /repos/{REPO}` |")
        print(f"| Remote last pushed | {gh['pushed_at']} | same API response |")
    else:
        print(f"| GitHub metrics | unconfirmed | {gh_err} |")
    if args.skip_nostr:
        print("| Nostr metrics | unconfirmed | "
              "skipped (--skip-nostr); not measured this run |")
    elif nostr["ok_relays"]:
        src = ("REQ to " + ", ".join(nostr["ok_relays"]) +
               "; lower bound only, partial relay coverage")
        print(f"| Nostr own notes (kind 1, deduped) | {nostr['own_notes']} | {src} |")
        print(f"| Nostr followers observed (kind 3, unique pubkeys) | "
              f"{nostr['followers_observed']} | {src} |")
        print(f"| Nostr reactions observed (kind 7) | "
              f"{nostr['reactions_observed']} | {src} |")
        print(f"| Nostr zap receipts observed (kind 9735) | "
              f"{nostr['zap_receipts_observed']} | {src} |")
        sats = (f"{nostr['memo_sats']} sats" if nostr["memo_sats"] is not None
                else "sats unconfirmed (no amount tag)")
        print(f"| Zaps mentioning `{MEMO_KEYWORD}` | "
              f"{nostr['memo_zaps']} / {sats} | zap-receipt text search; {src} |")
    else:
        print("| Nostr metrics | unconfirmed | all relays failed |")
    for failure in nostr["failures"]:
        print(f"| Relay failure | — | {failure} |")
    print()
    print("Sales/orders (Soul / Speedbot / Subnano) are not measured by "
          "this script; record them separately or leave unconfirmed.")
    return 0 if (gh or nostr["ok_relays"]) else 1


if __name__ == "__main__":
    sys.exit(main())
