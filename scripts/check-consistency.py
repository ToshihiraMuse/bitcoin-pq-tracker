#!/usr/bin/env python3
"""Consistency check: README.md vs services.json vs FUNDING.json.

Stdlib only, no network. Run before every weekly update (WEEKLY-UPDATE.md)
so prices, URLs, and support identifiers cannot silently drift apart.
Exit 0 = consistent, 1 = mismatch (details on stdout).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
readme = (ROOT / "README.md").read_text()
services = json.loads((ROOT / "services.json").read_text())
funding = json.loads((ROOT / "FUNDING.json").read_text())

errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


# 1. Every service URL in services.json must appear in README (except
#    profile-only entries, which must appear at least once as a profile).
for svc in services["services"]:
    url = svc.get("url") or svc.get("profile")
    if url:
        check(url in readme, f"URL in services.json missing from README: {url}")
    # Price tokens: "$2", "5 USDC", "2,000 sats" must be visible in README.
    price = svc.get("price")
    if isinstance(price, str):
        for token in re.findall(r"[\d,]+ (?:USDC|sats)", price):
            check(token in readme,
                  f"Price token {token!r} ({svc['name']}) missing from README")
    if "price_usd" in svc:
        token = f"${svc['price_usd']:g}"
        check(token in readme,
              f"Price {token} ({svc['name']}) missing from README")

# 2. Support identifiers must agree across README and services.json.
support = services.get("support", {})
for key in ("lightning_address", "nostr_npub", "zap_memo_keyword"):
    val = support.get(key)
    check(bool(val), f"services.json support.{key} missing")
    if val:
        check(val in readme, f"support.{key}={val} not found in README")

# 3. FUNDING.json Ethereum address must match README.
eth = funding["drips"]["ethereum"]["ownedBy"]
check(eth in readme, f"FUNDING.json address {eth} not found in README")

# 4. Internal markdown links must point at existing files.
md_files = [ROOT / md for md in
            ("README.md", "TIMELINE.md", "WEEKLY-UPDATE.md", "EXPERIMENT-LOG.md",
             "FAQ.md", "CONTRIBUTING.md", "SECURITY.md")]
for sub in ("digest", "announce"):
    md_files += sorted((ROOT / sub).glob("*.md")) if (ROOT / sub).exists() else []
for md_path in md_files:
    text = md_path.read_text()
    for target in re.findall(r"\]\(([^)]+)\)", text):
        if target.startswith(("http://", "https://", "#")):
            continue
        check((md_path.parent / target).exists(),
              f"{md_path.relative_to(ROOT)}: broken internal link {target}")

# 5. "Eight free sample analyses" claim vs numbered entry list.
entries = re.findall(r"entry\d+-[a-z0-9-]+\.md", readme)
check(len(set(entries)) == 8,
      f"Expected 8 distinct sample entries, found {len(set(entries))}")

# 6. feed.xml must cover exactly the digest files (regenerate with
#    scripts/build-feed.py); a stale feed silently drops subscribers.
import xml.etree.ElementTree as ET

digest_names = sorted(p.name for p in (ROOT / "digest").glob("*.md"))
try:
    feed_root = ET.parse(ROOT / "feed.xml").getroot()
    ns = "{http://www.w3.org/2005/Atom}"
    feed_digests = sorted(
        link.get("href", "").rsplit("/", 1)[-1]
        for entry in feed_root.findall(f"{ns}entry")
        for link in entry.findall(f"{ns}link"))
    check(feed_digests == digest_names,
          f"feed.xml entries {feed_digests} != digest files {digest_names} "
          "(run scripts/build-feed.py)")
except (OSError, ET.ParseError) as exc:
    check(False, f"feed.xml unreadable: {exc} (run scripts/build-feed.py)")

# 7. llms.txt (agent/LLM discovery index) must not go stale: it must name
#    the newest digest, the feed raw URL, services.json, and the support
#    identifiers, and its "Status as of" date must match README's.
try:
    llms = (ROOT / "llms.txt").read_text()
    latest = digest_names[-1] if digest_names else ""
    check(f"digest/{latest}" in llms,
          f"llms.txt does not link latest digest {latest}")
    for needle in ("feed.xml", "services.json",
                   support.get("lightning_address", ""),
                   support.get("nostr_npub", "")):
        check(bool(needle) and needle in llms,
              f"llms.txt missing {needle!r}")
    m_readme = re.search(r"## Status as of (\d{4}-\d{2}-\d{2})", readme)
    m_llms = re.search(r"Status as of (\d{4}-\d{2}-\d{2})", llms)
    check(bool(m_readme and m_llms and m_readme.group(1) == m_llms.group(1)),
          "llms.txt status date != README status date")
except OSError as exc:
    check(False, f"llms.txt unreadable: {exc}")

# 8. FAQ.md must not go stale or drift from the README status: same
#    status date, linked from README and llms.txt, and still carrying the
#    no-action answer, the seed-scam warning, and the core glossary terms.
try:
    faq = (ROOT / "FAQ.md").read_text()
    m_faq = re.search(r"Status as of (\d{4}-\d{2}-\d{2})", faq)
    check(bool(m_readme and m_faq and m_readme.group(1) == m_faq.group(1)),
          "FAQ.md status date != README status date")
    check("FAQ.md" in readme, "README does not link FAQ.md")
    check("FAQ.md" in llms, "llms.txt does not link FAQ.md")
    for needle in ("no self-custody action is currently required",
                   "No legitimate migration will ever ask for your seed",
                   "secp256k1", "P2MR", "SHRINCS", "Tripwire", "NUMS",
                   "BIP 363"):
        check(needle in faq, f"FAQ.md missing {needle!r}")
except OSError as exc:
    check(False, f"FAQ.md unreadable: {exc}")

# 9. CITATION.cff must stay citable and current: title, repo URL, CC BY
#    licence, and a date-released matching the README status date, and it
#    must be discoverable from README and llms.txt. A stale citation date
#    would send readers citing an old status as current.
try:
    cff = (ROOT / "CITATION.cff").read_text()
    for needle in ("cff-version:", "Bitcoin Post-Quantum Migration Tracker",
                   "https://github.com/ToshihiraMuse/bitcoin-pq-tracker",
                   "license: CC-BY-4.0"):
        check(needle in cff, f"CITATION.cff missing {needle!r}")
    m_cff = re.search(r"date-released:\s*(\d{4}-\d{2}-\d{2})", cff)
    check(bool(m_readme and m_cff and m_readme.group(1) == m_cff.group(1)),
          "CITATION.cff date-released != README status date")
    check("CITATION.cff" in readme, "README does not mention CITATION.cff")
    check("CITATION.cff" in llms, "llms.txt does not mention CITATION.cff")
except OSError as exc:
    check(False, f"CITATION.cff unreadable: {exc}")

# 10. CONTRIBUTING.md + issue templates must keep the correction path
#     usable: evidence standard (primary source, date, reproducible
#     numbers), the never-a-seed warning, required template fields, and
#     discoverability from README and llms.txt. Without this the templates
#     could silently lose the fields triage depends on.
try:
    contrib = (ROOT / "CONTRIBUTING.md").read_text()
    for needle in ("primary source", "Reproducible numbers",
                   "Never post a seed phrase", "check-consistency.py",
                   "CC BY 4.0"):
        check(needle in contrib, f"CONTRIBUTING.md missing {needle!r}")
    check("CONTRIBUTING.md" in readme, "README does not link CONTRIBUTING.md")
    check("CONTRIBUTING.md" in llms, "llms.txt does not link CONTRIBUTING.md")
    for tmpl, needles in (
            ("correction.yml", ("name: Correction", "id: claim",
                                "id: source", "id: date-true",
                                "seed phrase")),
            ("new-development.yml", ("name: New development", "id: what",
                                     "id: source", "id: date",
                                     "seed phrase")),
            ("config.yml", ("blank_issues_enabled:", "CONTRIBUTING.md",
                            "FAQ.md"))):
        text = (ROOT / ".github" / "ISSUE_TEMPLATE" / tmpl).read_text()
        for needle in needles:
            check(needle in text, f"ISSUE_TEMPLATE/{tmpl} missing {needle!r}")
        if tmpl != "config.yml":
            check(text.count("required: true") >= 3,
                  f"ISSUE_TEMPLATE/{tmpl} lost required fields")
except OSError as exc:
    check(False, f"CONTRIBUTING/issue templates unreadable: {exc}")

# 11. SECURITY.md must keep the private reporting route and the anti-scam
#     commitments intact: what counts, the never-a-secret rule, the honest
#     no-bounty statement, and support identifiers never changing by DM
#     alone. Losing any of these silently reopens the impersonation /
#     address-substitution hole the policy exists to close.
try:
    security = (ROOT / "SECURITY.md").read_text()
    for needle in ("private vulnerability reporting",
                   "Never include a seed phrase",
                   "no bug bounty",
                   "never by direct message",
                   "impersonating",
                   "CONTRIBUTING.md"):
        check(needle in security, f"SECURITY.md missing {needle!r}")
    check("SECURITY.md" in readme, "README does not link SECURITY.md")
    check("SECURITY.md" in llms, "llms.txt does not link SECURITY.md")
    check("SECURITY.md" in contrib,
          "CONTRIBUTING.md does not link SECURITY.md")
except OSError as exc:
    check(False, f"SECURITY.md unreadable: {exc}")

# 12. Weekly-digest rollover must not go stale (found by rehearsing
#     WEEKLY-UPDATE.md: copying the previous digest left the title
#     issue/date and bottom-line date stale while this checker passed,
#     and a TEMPLATE.md inside digest/ broke rule 6 opaquely). Guard:
#     digest/ holds only YYYY-MM-DD.md, no TODO survives into a digest,
#     the newest digest's title number/date and bottom-line date match
#     its filename, README "Latest issue" and the llms.txt label point
#     at it, and CITATION.cff version is the dotted status date.
try:
    all_digest = sorted(p.name for p in (ROOT / "digest").glob("*.md"))
    for name in all_digest:
        check(bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}\.md", name)),
              f"digest/{name}: only YYYY-MM-DD.md belongs in digest/ "
              "(use scripts/new-digest.py; templates break the feed)")
    dated = [n for n in all_digest
             if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.md", n)]
    for name in dated:
        check("TODO" not in (ROOT / "digest" / name).read_text(),
              f"digest/{name}: TODO placeholder left in a published digest")
    if dated:
        latest_name, latest_date = dated[-1], dated[-1][:-3]
        latest_text = (ROOT / "digest" / latest_name).read_text()
        check(latest_text.startswith(
                  f"# Bitcoin post-quantum weekly digest #{len(dated)} "
                  f"— {latest_date}"),
              f"digest/{latest_name}: title must be 'digest "
              f"#{len(dated)} — {latest_date}' (stale copy of a prior issue?)")
        check(f"## Bottom line for holders (as of {latest_date})"
              in latest_text,
              f"digest/{latest_name}: bottom-line date != {latest_date}")
        check(f"Latest issue: [digest #{len(dated)}, {latest_date}]"
              f"(digest/{latest_name})" in readme,
              f"README Latest issue does not point at digest #{len(dated)}"
              f" ({latest_name})")
        check(f"Latest weekly digest ({latest_date})" in llms,
              f"llms.txt latest-digest label date != {latest_date}")
    if m_readme:
        check(f'version: "{m_readme.group(1).replace("-", ".")}"' in cff,
              "CITATION.cff version != dotted README status date")
except (OSError, NameError) as exc:
    check(False, f"digest rollover check unreadable: {exc}")

# 13. feed.xml content (not just its entry filenames, rule 6) must match
#     the digests and be valid Atom: RFC 4287 requires a feed author, and
#     each entry's title/updated/id/summary must equal what build-feed.py
#     would generate today. Editing a digest's bottom line without
#     re-running build-feed.py otherwise leaves subscribers reading the
#     old summary -- potentially the opposite holder instruction.
try:
    import importlib.util
    sys.dont_write_bytecode = True  # keep the worktree clean
    spec = importlib.util.spec_from_file_location(
        "build_feed", ROOT / "scripts" / "build-feed.py")
    build_feed = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build_feed)
    ns = "{http://www.w3.org/2005/Atom}"
    author = feed_root.find(f"{ns}author/{ns}name")
    check(author is not None and bool((author.text or "").strip()),
          "feed.xml: missing Atom <author><name> (RFC 4287; "
          "run scripts/build-feed.py)")
    check(feed_root.find(f"{ns}rights") is not None,
          "feed.xml: missing <rights> (run scripts/build-feed.py)")
    for entry in feed_root.findall(f"{ns}entry"):
        href = entry.find(f"{ns}link").get("href", "")
        name = href.rsplit("/", 1)[-1]
        path = ROOT / "digest" / name
        if not path.exists():
            continue  # rule 6 already reports the filename mismatch
        text = path.read_text()
        title_m = re.search(r"^# (.+)$", text, re.M)
        check((entry.findtext(f"{ns}title") or "") ==
              (title_m.group(1).strip() if title_m else ""),
              f"feed.xml entry {name}: title != digest H1 "
              "(stale feed; run scripts/build-feed.py)")
        check((entry.findtext(f"{ns}updated") or "") ==
              f"{name[:-3]}T00:00:00Z",
              f"feed.xml entry {name}: updated != filename date")
        check((entry.findtext(f"{ns}id") or "") == href,
              f"feed.xml entry {name}: id != link href")
        check((entry.findtext(f"{ns}summary") or "") ==
              build_feed.summary_of(text),
              f"feed.xml entry {name}: summary != digest bottom line "
              "(stale feed; run scripts/build-feed.py)")
except Exception as exc:  # feed_root/build_feed load failure
    check(False, f"feed content check unreadable: {exc}")

# 14. .github/FUNDING.yml (the GitHub Sponsor button -- a money funnel
#     readers click without reading the README) must point exactly at
#     the destinations services.json already vouches for: the CoinOS
#     profile derived from the Lightning Address, the Soul.Markets
#     profile, and the Speedbot PQ-brief listing. A substituted URL
#     here would silently redirect sponsor money (SECURITY.md's
#     address-substitution case) while every other rule stayed green.
try:
    funding_yml = (ROOT / ".github" / "FUNDING.yml").read_text()
    m_custom = re.search(r"^custom:\s*\[(.*)\]\s*$", funding_yml, re.M)
    custom_urls = (re.findall(r'"([^"]+)"', m_custom.group(1))
                   if m_custom else [])
    ln_user = support.get("lightning_address", "").split("@")[0]
    soul_profile = next((s["profile"] for s in services["services"]
                         if s.get("platform") == "Soul.Markets"), "")
    speedbot_pq = next((s["url"] for s in services["services"]
                        if s.get("platform") == "Speedbot"
                        and "post-quantum" in s["name"]), "")
    expected = [f"https://coinos.io/{ln_user}", soul_profile, speedbot_pq]
    check(custom_urls == expected,
          f".github/FUNDING.yml custom URLs {custom_urls} != expected "
          f"{expected} (derived from services.json; a mismatch is a "
          "possible sponsor-money redirect -- verify before pushing)")
    check(len(custom_urls) <= 4
          and all(u.startswith("https://") for u in custom_urls),
          ".github/FUNDING.yml: GitHub allows at most 4 custom URLs, "
          "https only")
    check("Sponsor button" in readme,
          "README does not mention the GitHub Sponsor button "
          "(.github/FUNDING.yml) -- readers cannot tell it is ours")
except OSError as exc:
    check(False, f".github/FUNDING.yml unreadable: {exc}")

# 15. TIMELINE.md is the dated log readers cite, but no rule guarded it:
#     a weekly bump could advance the README "Status as of" date while
#     the timeline's newest entry stayed a week behind (or an entry was
#     appended out of order), and every other rule stayed green -- the
#     tracker would claim a fresh check its own log does not show.
#     Guard: entry dates (incl. ranges like 2026-12-13/14, keyed by
#     their end date) are non-decreasing, none is after the status
#     date, and the newest entry is dated exactly the status date
#     (WEEKLY-UPDATE.md already requires a dated line every week,
#     including explicit no-change weeks).
try:
    timeline = (ROOT / "TIMELINE.md").read_text()
    entry_dates = []
    for ymd, end_day in re.findall(
            r"^- \*\*(\d{4}-\d{2}-\d{2})(?:/(\d{2}))?\*\*",
            timeline, re.M):
        entry_dates.append(ymd[:8] + end_day if end_day else ymd)
    check(bool(entry_dates), "TIMELINE.md: no dated entries found")
    check(entry_dates == sorted(entry_dates),
          f"TIMELINE.md entries out of chronological order: {entry_dates}")
    if entry_dates and m_readme:
        check(entry_dates[-1] == m_readme.group(1),
              f"TIMELINE.md newest entry {entry_dates[-1]} != README "
              f"status date {m_readme.group(1)} (add this week's dated "
              "line -- an explicit no-change line counts -- or the "
              "status date claims a check the log does not show)")
    check("TIMELINE.md" in readme, "README does not link TIMELINE.md")
    check("TIMELINE.md" in llms, "llms.txt does not link TIMELINE.md")
except OSError as exc:
    check(False, f"TIMELINE.md unreadable: {exc}")

# 16. services.json is the machine-readable catalog agents buy from, but
#     rule 1 only checked each price token exists *somewhere* in README:
#     swapping two Soul.Markets prices (brief $2 <-> fact check $1) or
#     leaving "updated" a week stale passed every rule, so the catalog
#     could contradict the README price list it claims to mirror.
#     Guard: "updated" equals the README status date, the free-resource
#     URL is the repo README links, (platform, name) pairs are unique,
#     and every price_usd service appears in README as "name ($price)"
#     paired (normalising case, dashes, and "and" vs "/").
def _norm(text):
    text = text.lower().replace("–", "-").replace("-", " ")
    return re.sub(r"\s+", " ", text.replace(" and ", "/")).strip()


try:
    check(bool(m_readme) and services.get("updated") == m_readme.group(1),
          f"services.json updated={services.get('updated')!r} != README "
          f"status date {m_readme.group(1) if m_readme else '?'} "
          "(bump it with the weekly dates; agents read it as freshness)")
    free_url = services.get("free_resource", {}).get("url", "")
    check(bool(free_url) and free_url in readme,
          f"services.json free_resource.url {free_url!r} not in README")
    pairs = [(s.get("platform"), s.get("name"))
             for s in services["services"]]
    check(len(pairs) == len(set(pairs)),
          f"services.json duplicate (platform, name) pairs: {pairs}")
    norm_readme = _norm(readme)
    for svc in services["services"]:
        if "price_usd" in svc:
            price = svc["price_usd"]
            token = f"${price:g}" if float(price).is_integer() \
                else f"${price:.2f}"
            check(f"{_norm(svc['name'])} ({token})" in norm_readme,
                  f"README does not pair {svc['name']!r} with {token} "
                  f"({svc.get('platform')}); price swapped or renamed?")
except (KeyError, NameError) as exc:
    check(False, f"services.json catalog check unreadable: {exc}")

# 17. First-screen bottom line + in-page navigation (reader landing):
#     the dated "Bottom line" box sits before "Follow updates"/paid
#     briefs so a first-time reader sees the holder answer and the free
#     subscribe path before any monetisation. It duplicates the status
#     claim, so its date must equal the status date and its
#     no-action wording must agree with the status section; every
#     ](#anchor) link must resolve to an <a id> or a heading slug
#     (rule 4 skips anchors, so a renamed heading would silently break
#     the contents line and the shareable #status deep link).
try:
    m_bottom = re.search(r"\*\*Bottom line \((\d{4}-\d{2}-\d{2})\):([^*]*)\*\*",
                         readme)
    check(bool(m_bottom), "README first-screen Bottom line box missing")
    if m_bottom and m_readme:
        check(m_bottom.group(1) == m_readme.group(1),
              f"Bottom line date {m_bottom.group(1)} != status date "
              f"{m_readme.group(1)} (bump both weekly)")
        check(m_bottom.start() < readme.index("## Follow updates"),
              "Bottom line box must precede Follow updates/paid briefs")
        phrase = "no self-custody action is currently required"
        status_section = readme[m_readme.start():]
        _flat = lambda s: re.sub(r"\s+", " ", s.replace(">", " ")).lower()
        check((phrase in _flat(m_bottom.group(2)))
              == (phrase in _flat(status_section)),
              "Bottom line no-action wording disagrees with status section")
    anchors = set(re.findall(r'<a id="([^"]+)"></a>', readme))
    for heading in re.findall(r"^#{1,6} (.+)$", readme, re.M):
        slug = re.sub(r"[^a-z0-9 _-]", "", heading.lower()).replace(" ", "-")
        anchors.add(slug)
    for target in re.findall(r"\]\(#([^)]+)\)", readme):
        check(target in anchors, f"README broken in-page anchor #{target}")
    check("status" in anchors, 'shareable <a id="status"> anchor missing')
except (NameError, ValueError) as exc:
    check(False, f"bottom-line/anchor check unreadable: {exc}")

if errors:
    print("INCONSISTENT:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"OK: {len(services['services'])} services, support ids, FUNDING + "
      f"Sponsor-button URLs, "
      f"internal links, feed.xml (Atom author + entry content), "
      f"llms.txt, FAQ.md, CITATION.cff, "
      "CONTRIBUTING.md + issue templates, SECURITY.md, "
      "digest rollover, TIMELINE.md freshness/order, "
      "services.json catalog pairing/freshness, "
      "first-screen bottom line + in-page anchors, "
      "8 sample entries consistent.")
