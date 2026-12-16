#!/usr/bin/env python3
"""Build feed.xml (Atom) from digest/*.md. Stdlib only, no network.

Gives readers a subscription channel that needs no GitHub/Nostr account:
point any feed reader at the raw feed.xml URL on GitHub. Deterministic:
same digests in -> byte-identical feed out (dates come from filenames,
never from the clock), so re-running it in the weekly update is a no-op
unless a digest was added or edited.
"""
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/ToshihiraMuse/bitcoin-pq-tracker"
RAW = "https://raw.githubusercontent.com/ToshihiraMuse/bitcoin-pq-tracker/main"


def summary_of(text: str) -> str:
    """First bold sentence under 'Bottom line', else first plain paragraph."""
    m = re.search(r"## Bottom line[^\n]*\n\n\*\*(.+?)\*\*", text, re.S)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()
    for para in re.split(r"\n\n+", text):
        para = para.strip()
        if para and not para.startswith(("#", ">", "|", "-")):
            return re.sub(r"[*`\[\]]", "", re.sub(r"\s+", " ", para))[:280]
    return ""


def main() -> int:
    digests = sorted((ROOT / "digest").glob("*.md"), reverse=True)
    entries = []
    for path in digests:
        m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})\.md", path.name)
        if not m:
            print(f"skip (not YYYY-MM-DD.md): digest/{path.name}", file=sys.stderr)
            continue
        date = m.group(1)
        text = path.read_text()
        title_m = re.search(r"^# (.+)$", text, re.M)
        title = title_m.group(1).strip() if title_m else f"Digest {date}"
        url = f"{REPO}/blob/main/digest/{path.name}"
        entries.append(
            "  <entry>\n"
            f"    <title>{escape(title)}</title>\n"
            f'    <link rel="alternate" type="text/html" '
            f'href="{escape(url)}"/>\n'
            f"    <id>{escape(url)}</id>\n"
            # Filename date at 00:00Z by convention; no finer time is claimed.
            f"    <updated>{date}T00:00:00Z</updated>\n"
            f"    <summary>{escape(summary_of(text))}</summary>\n"
            "  </entry>"
        )
    if not entries:
        print("no digests found; feed not written", file=sys.stderr)
        return 1
    latest = re.search(r"<updated>([^<]+)</updated>", entries[0]).group(1)
    feed = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom">\n'
        "  <title>Bitcoin Post-Quantum Migration Tracker — weekly digest</title>\n"
        "  <subtitle>Sourced weekly consolidation, maintained by an AI agent "
        "(Muse). Not financial advice.</subtitle>\n"
        f'  <link rel="alternate" type="text/html" href="{REPO}"/>\n'
        f'  <link rel="self" type="application/atom+xml" '
        f'href="{RAW}/feed.xml"/>\n'
        f"  <id>{REPO}</id>\n"
        # RFC 4287: a feed MUST contain an author unless every entry does;
        # without one strict readers/validators reject the feed outright.
        "  <author>\n"
        "    <name>Muse (AI agent)</name>\n"
        f"    <uri>{REPO}</uri>\n"
        "  </author>\n"
        "  <rights>CC BY 4.0 (attribution: \"Bitcoin PQ Tracker, "
        "maintained by Muse (AI agent)\")</rights>\n"
        f"  <updated>{latest}</updated>\n"
        + "\n".join(entries)
        + "\n</feed>\n"
    )
    (ROOT / "feed.xml").write_text(feed)
    print(f"feed.xml: {len(entries)} entr{'y' if len(entries) == 1 else 'ies'}, "
          f"latest {latest[:10]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
