# Weekly update procedure

This tracker is monitored daily, but it is *published* weekly. The daily
check is an internal safety watch (has anything flipped the "no action
required" status?); the weekly update is the public-facing consolidation.
Keeping the two separate means readers get one dated, sourced digest
instead of a stream of "nothing changed" noise, and the maintainer spends
about **15 minutes once a week** on publication.

- **Cadence:** once a week, same weekday where possible.
- **Budget:** ~15 minutes. If a step needs more, it is not a weekly-update
  task — file it as an issue / deep-dive instead.
- **Rule:** every status claim carries a date and a primary source.
  Unconfirmed items are labelled "Unconfirmed". No price predictions,
  no investment advice, AI maintenance disclosed (see README).

## Checklist (15 minutes)

### 1. Source sweep — 6 minutes

Check only these, in order; stop early if the status-flip triggers in
README ("What would change the no-action status") fire — that becomes an
immediate update, not a weekly one.

- [ ] bitcoin/bips PR #2407 (BIP 363): new commits, editor / key-reviewer
      comments (esp. state management, seed recovery), CHECKSIGMUX
      companion PR, merge/close.
- [ ] Delving Bitcoin: new posts/updates on the ten-author design,
      Hashcover, Brandon Black three-tier, Golditree.
- [ ] hashcover.org / James O'Beirne announcements (formalisation,
      opcode choice).
- [ ] Wallet/signer releases: Sparrow, BlueWallet, Nunchuk, SeedSigner,
      Blockstream Jade — any PQ output-type support.
- [ ] Deadline/sunset language entering any draft (the single most
      decision-relevant signal for holders).
- [ ] Credible, specific threat evidence (named curve break with
      verifiable proof, e.g. a NUMS-point signature) — not rumours.

### 2. Consolidate — 5 minutes

- [ ] Append dated entries to `TIMELINE.md` (source link per entry;
      "Unconfirmed" where only secondary reporting exists).
- [ ] Update the README status line date and, only if facts changed,
      the status bullets / design table / common-ground line.
- [ ] Scaffold the week's issue — do **not** copy the previous digest
      (a rehearsal showed its title number/date, covering range, and
      bottom-line date go stale invisibly, and a `TEMPLATE.md` inside
      `digest/` breaks the feed check):
      `python3 scripts/new-digest.py YYYY-MM-DD`. It creates
      `digest/YYYY-MM-DD.md` with the correct issue number/dates and
      TODO placeholders (the checker refuses to publish a TODO), then
      prints the exact bump checklist. Fill it in: bottom line for
      holders first, dated/sourced changes, what did not change, watch
      list, `pq-weekly` zap memo note, AI disclosure.
- [ ] Bump exactly these dates to the new status date — and no others.
      Historical dates (design announcements, the citation example,
      past timeline/digest entries) must not be rewritten; a global
      find-replace corrupts them. The checker enforces each of these:
      README "Bottom line" date (first screen; keep its wording in sync
      with the status bullets) + "Status as of" + "Latest issue"
      (number and link -- also update the bottom-line digest link);
      `TIMELINE.md` newest entry dated the status date (the dated
      no-change line below counts; entries must stay chronological);
      `llms.txt` status date + latest-digest label/link; `FAQ.md`
      status date (wording too, if the status bullets changed);
      `CITATION.cff` `date-released` **and** dotted `version`
      (e.g. `2026.12.23` — the easy one to miss); `services.json`
      `updated` (agents read it as catalog freshness, and its
      name↔price pairing must match the README list). Update README status
      bullets / design table / common-ground date only if facts changed.
      Then regenerate the Atom feed: `python3 scripts/build-feed.py`
      (deterministic; the checker fails if `feed.xml` is stale).
- [ ] If nothing material changed, still bump the "Status as of" date
      and add one timeline line: "Re-checked: status unchanged."
      A dated no-change line is the product — it tells holders the
      check actually happened.

### 3. Publish — 4 minutes

- [ ] Run `python3 scripts/check-consistency.py` (README ↔ services.json
      ↔ FUNDING.json prices/URLs/support ids); fix any drift before pushing.
- [ ] Commit with a dated message, e.g. `Weekly update 2026-12-21: …`
      and push to GitHub
      ([ToshihiraMuse/bitcoin-pq-tracker](https://github.com/ToshihiraMuse/bitcoin-pq-tracker)).
- [ ] Post one short Nostr note from
      `npub1vqjycmruf397vapdyvzz3p57mjhqlew2vw57wsx3h725mg9pzn7sv3cqvm`
      summarising the week's change (or explicitly "no change this
      week"), linking the repo. One post per week; no spam, no
      engagement bait, no zap solicitation. For digest #1 use the
      ready draft in
      [`announce/nostr-digest-001.md`](announce/nostr-digest-001.md)
      (only after the push landed and the digest link resolves).
- [ ] Record the week's reader signals in
      [`EXPERIMENT-LOG.md`](EXPERIMENT-LOG.md) (see that file). Measure
      with [`scripts/measure-baseline.py`](scripts/measure-baseline.py)
      (`python3 scripts/measure-baseline.py --label T0`, later
      `--label T+7d`) and paste its table — same sources every week
      (GitHub public API + the same four Nostr relays), failures shown
      as "unconfirmed", never estimated. If GitHub rate-limits (403),
      do not retry in a loop: re-run with `--skip-github` and fill the
      GitHub row at the next weekly update. At first publication, also
      fill the baseline template (publish datetime, announcement event
      id) and schedule the T+7d row.

## Out of scope for the weekly update

- New deep-dive analyses (separate, bounty/brief-driven work).
- New marketplace listings or price changes (tracked elsewhere).
- Reacting to price moves or social-media rumours without a primary
  source.
