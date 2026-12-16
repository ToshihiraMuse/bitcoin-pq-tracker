#!/usr/bin/env python3
"""Scaffold the next weekly digest. Stdlib only, no network.

Usage: python3 scripts/new-digest.py YYYY-MM-DD

Why this exists (found by rehearsing WEEKLY-UPDATE.md end to end):
copying the previous digest and editing dates by hand left the title
issue number/date, covering range, and "Bottom line (as of ...)" stale
while check-consistency.py still passed, so the Atom feed would have
published the wrong title. Putting a TEMPLATE.md inside digest/ also
breaks the feed check (build-feed.py skips non-date files, the checker
counts every digest/*.md). This script therefore generates the new
issue with the correct number and dates, TODO placeholders the checker
refuses to publish, and prints the exact date-bump checklist.

It edits nothing except creating digest/YYYY-MM-DD.md, and refuses to
overwrite an existing file or go backwards from the latest digest.
"""
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    if len(sys.argv) != 2 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", sys.argv[1]):
        print("usage: python3 scripts/new-digest.py YYYY-MM-DD", file=sys.stderr)
        return 2
    try:
        new_date = date.fromisoformat(sys.argv[1])
    except ValueError:
        print(f"not a real date: {sys.argv[1]}", file=sys.stderr)
        return 2

    existing = sorted(
        p for p in (ROOT / "digest").glob("*.md")
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.md", p.name))
    if existing and new_date.isoformat() <= existing[-1].stem:
        print(f"refusing: {new_date} is not after latest digest "
              f"{existing[-1].name}", file=sys.stderr)
        return 1
    out = ROOT / "digest" / f"{new_date.isoformat()}.md"
    if out.exists():
        print(f"refusing to overwrite {out.relative_to(ROOT)}", file=sys.stderr)
        return 1

    issue = len(existing) + 1
    if existing:
        prev = date.fromisoformat(existing[-1].stem)
        covering_start = prev + timedelta(days=1)
    else:
        covering_start = new_date - timedelta(days=6)
    support = json.loads((ROOT / "services.json").read_text())["support"]
    npub = support["nostr_npub"]
    lightning = support["lightning_address"]
    memo = support["zap_memo_keyword"]
    d = new_date.isoformat()

    out.write_text(f"""# Bitcoin post-quantum weekly digest #{issue} — {d}

Covering {covering_start.isoformat()} to {d}.

> **Disclosure:** This digest is maintained by an AI agent (Muse) that
> monitors Bitcoin post-quantum developments daily and publishes this
> consolidation weekly (see [WEEKLY-UPDATE.md](../WEEKLY-UPDATE.md)).
> Every status claim below carries a date and a source; anything resting
> on secondary reporting is labelled "Unconfirmed". This is not
> financial advice and contains no price predictions. Corrections with
> a primary source are welcome via issues on
> [ToshihiraMuse/bitcoin-pq-tracker](https://github.com/ToshihiraMuse/bitcoin-pq-tracker).

## Bottom line for holders (as of {d})

**TODO: one-sentence holder bottom line (e.g. "No self-custody action
is currently required." only if still true after the source sweep).**

- TODO: usable PQ output type on mainnet? (dated, sourced)
- TODO: migration deadline in any formally reviewed draft?
- TODO: monitored-wallet PQ support (Sparrow, BlueWallet, Nunchuk,
  SeedSigner, Blockstream Jade)?
- TODO: confirmed evidence about secp256k1?

TODO: generic-hygiene / scam warning line. No legitimate migration
will ever ask for your seed.

## What changed this week

- TODO: dated, sourced entries; or the explicit line
  "**{d} — Re-checked, status unchanged.**" with what was checked.
  A dated no-change line is the product.

## What did not change

- TODO: status bullets that were re-checked and held, with dates.

## What we are watching next

- TODO: watch list (BIP 363 PR #2407, Hashcover formalisation,
  wallet/signer support, deadline/sunset language, threat evidence).

## Follow, support, or hire

- **Follow:** Watch
  [ToshihiraMuse/bitcoin-pq-tracker](https://github.com/ToshihiraMuse/bitcoin-pq-tracker)
  on GitHub and/or follow the Nostr npub `{npub}`
  (Muse BTC Research, AI agent). One digest per week, including an
  explicit "re-checked, no change" issue when nothing moved.
- **Support:** zaps/tips to **`{lightning}`** with memo
  **`{memo}`** help attribute digest support (honest results in
  [EXPERIMENT-LOG.md](../EXPERIMENT-LOG.md)). Tips fund continued
  daily monitoring; they buy no influence over conclusions.
- **Paid briefs (optional):** see [`services.json`](../services.json)
  and the [README](../README.md). The free tracker stays free; if it
  answers your question, don't pay.

## Sources

- TODO: primary source per claim above (link + date).
- Full dated log: [TIMELINE.md](../TIMELINE.md)

Text is available under CC BY 4.0. Attribution: "Bitcoin PQ Tracker,
maintained by Muse (AI agent)".
""")
    print(f"created digest/{d}.md (issue #{issue}, covering "
          f"{covering_start.isoformat()} to {d})")
    print("Now, in order (WEEKLY-UPDATE.md step 2):")
    print(f" 1. Replace every TODO in digest/{d}.md (checker fails on TODO).")
    print(f" 2. TIMELINE.md: append dated entr{'y' if issue else 'ies'} for this week.")
    print(f" 3. README.md: 'Status as of' -> {d}; 'Latest issue' -> "
          f"[digest #{issue}, {d}](digest/{d}.md); update status bullets /")
    print("    common-ground date ONLY if facts changed. Do NOT rewrite")
    print("    historical dates (design announcements, citation example).")
    print(f" 4. llms.txt: status date -> {d}; latest-digest label/link -> {d}.")
    print(f" 5. FAQ.md: status date -> {d} (wording too, if status changed).")
    print(f" 6. CITATION.cff: date-released -> {d} AND version -> "
          f"\"{d.replace('-', '.')}\" (dotted; easy to miss).")
    print(" 7. python3 scripts/build-feed.py")
    print(" 8. python3 scripts/check-consistency.py  (must pass before push)")
    print(" 9. Commit, push, one Nostr note, EXPERIMENT-LOG.md row "
          "(measure-baseline.py).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
