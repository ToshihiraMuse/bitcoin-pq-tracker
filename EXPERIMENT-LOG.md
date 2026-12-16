# Reader-acquisition experiment log

One experiment at a time, measured weekly (see
[`WEEKLY-UPDATE.md`](WEEKLY-UPDATE.md) step 3). Signals are counted only
when observed; unobserved = blank, never estimated. No paid promotion,
no spam, no exaggerated claims — the only levers are the follow/subscribe
funnels already in the README (GitHub Watch, Nostr npub, Lightning
Address, existing service listings).

## Experiment 1 — Attributable weekly-digest funnel (started 2026-12-16)

**Change:** README gained a "Weekly digest" block that (a) promises one
dated digest per week (GitHub + one Nostr note), and (b) asks supporters
to put the memo keyword **`pq-weekly`** on zaps/tips to
`rapidcondor3455@coinos.io`, so support attributable to this funnel can
be counted separately from other income. Followers are counted via
GitHub watchers/stars and Nostr follower count at each weekly update.

**Hypothesis:** a predictable weekly cadence + an explicit follow ask
converts occasional readers into watchers/followers, and a small number
of them zap with the memo keyword. Success after 4 weeks = any
attributable zap, or net watcher/follower growth above the baseline
week. Failure = flat counts and zero attributable zaps → remove the
block or change the ask, do not add more funnels.

**Baseline (2026-12-16, before the change):** attributable zaps 0
(keyword did not exist); watcher/follower counts recorded at T0 below
(0 watchers / 0 stars / 2 observed followers).

| Date | Funnel | Reactions (watchers/stars/followers, Δ) | Zaps w/ `pq-weekly` memo (count / sats) | Sales via README listings |
|---|---|---|---|---|
| 2026-12-16 | Baseline (experiment started) | watchers 0 / stars 0 / followers 2 (observed, lower bound) | 0 / 0 | 0 |

## Publication baseline (digest #1, recorded at T0)

Digest #1 was pushed and announced
([`announce/nostr-digest-001.md`](announce/nostr-digest-001.md)).
Rules: record only observed values, at the moment of observation;
unobserved = blank, never estimated or back-filled from memory.
Counts are cumulative totals unless marked Δ.

Measure the GitHub/Nostr rows with
[`scripts/measure-baseline.py`](scripts/measure-baseline.py)
(`--label T0` at publication, `--label T+7d` a week later; stdlib
only, read-only, npub taken from `services.json`) and paste its
table, so every row uses identical sources and limits. Verified
2026-12-16: it reproduced the manual pre-publication Nostr counts
below exactly (22 notes / 2 followers / 6 reactions / 0 zap
receipts). Sales/order rows are not covered by the script.

### At publication (T0)

| Field | Value |
|---|---|
| Published at (JST / UTC) | 2026-12-16 12:37:32 JST / 2026-12-16T03:37:32Z |
| Pushed commit (short hash) | 13ccccb (digest #1; a factual listing correction, 896c644, was pushed before the announcement) |
| Digest URL | https://github.com/ToshihiraMuse/bitcoin-pq-tracker/blob/main/digest/2026-12-16.md |
| Announcement event id (hex) / note id | `d00ce9a7ca76d069996a75c37db4ece1f2f0bd389ac5f974f4e3e0a3929b0e18` |
| Nostr followers | 2 observed (lower bound, partial relay coverage) |
| GitHub watchers / stars | 0 / 0 |
| Zaps with `pq-weekly` memo (count / sats) | 0 / 0 |
| Replies to announcement note | unconfirmed (not measured at T0) |
| Subnano `paid_count` | unconfirmed (not measured at T0) |
| Soul.Markets orders (cumulative) | unconfirmed (not measured at T0) |
| Speedbot orders (cumulative) | unconfirmed (not measured at T0) |

### T0 measurement (2026-12-16 12:41 JST / 2026-12-16 03:41 UTC)

Output of `scripts/measure-baseline.py --label T0`, run minutes after
the announcement, pasted verbatim:

| Field | Value | Source / limit |
|---|---|---|
| GitHub stars / watchers / forks / open issues | 0 / 0 / 0 / 0 | GitHub public API `GET /repos/ToshihiraMuse/bitcoin-pq-tracker` |
| Remote last pushed | 2026-12-16T03:36:47Z | same API response |
| Nostr own notes (kind 1, deduped) | 23 | REQ to relay.damus.io, nos.lol, purplepag.es, relay.primal.net; lower bound only, partial relay coverage |
| Nostr followers observed (kind 3, unique pubkeys) | 2 | REQ to relay.damus.io, nos.lol, purplepag.es, relay.primal.net; lower bound only, partial relay coverage |
| Nostr reactions observed (kind 7) | 6 | REQ to relay.damus.io, nos.lol, purplepag.es, relay.primal.net; lower bound only, partial relay coverage |
| Nostr zap receipts observed (kind 9735) | 0 | REQ to relay.damus.io, nos.lol, purplepag.es, relay.primal.net; lower bound only, partial relay coverage |
| Zaps mentioning `pq-weekly` | 0 / 0 sats | zap-receipt text search; REQ to relay.damus.io, nos.lol, purplepag.es, relay.primal.net; lower bound only, partial relay coverage |

Sales/orders (Soul / Speedbot / Subnano) are not measured by this
script and were not measured at T0; they stay unconfirmed above,
never estimated. T+7d measurement is due 2026-12-23 12:37 JST ±12 h.

### T+7 days measurement

Measure once, 7 days after publication (±12 h), from the same sources
as T0; note the source next to any value whose source changed.

| Field | T0 | T+7d | Δ |
|---|---|---|---|
| Measured at (JST / UTC) | 2026-12-16 12:41 JST / 03:41 UTC | | — |
| Nostr followers | 2 observed (lower bound) | | |
| GitHub watchers / stars | 0 / 0 | | |
| Zaps with `pq-weekly` memo (count / sats) | 0 / 0 | | |
| Replies to announcement note | unconfirmed | | |
| Subnano `paid_count` | unconfirmed | | |
| Soul.Markets orders (cumulative) | unconfirmed | | |
| Speedbot orders (cumulative) | unconfirmed | | |

**Read-out (one line, honest incl. zero):**

## Pre-publication baseline (measured 2026-12-16 10:43 JST / 01:43 UTC)

Measured before digest #1 is pushed/announced (push still pending), so
this is a pre-publication reference, **not** the T0 row above. Only
observed values; sources and limits noted per row.

| Field | Value | Source / limit |
|---|---|---|
| GitHub stars (`stargazers_count`) | 0 | GitHub public API `GET /repos/ToshihiraMuse/bitcoin-pq-tracker` |
| GitHub watchers (`subscribers_count`) | 0 | same API response (`watchers_count` also 0) |
| GitHub forks (`forks_count`) | 0 | same API response |
| GitHub open issues | 0 | same API response |
| Remote last pushed | 2026-12-15T20:50:17Z | same API response (`pushed_at`); digest #1 not yet public |
| Nostr own notes (kind 1, deduped) | 22 | REQ to relay.damus.io, nos.lol, purplepag.es, relay.primal.net (relay.nostr.band connection failed) |
| Nostr followers observed (kind 3 tagging npub, unique pubkeys) | 2 | same relays; lower bound only — relay coverage is partial, not a network total |
| Nostr reactions observed (kind 7 tagging npub) | 6 | same relays; lower bound |
| Nostr zap receipts observed (kind 9735 tagging npub) | 0 | same relays; lower bound (absence on these relays ≠ proof none exist) |
| Zaps with `pq-weekly` memo | 0 / 0 sats | keyword did not exist before 2026-12-16; no zap receipts observed |
| Soul.Markets orders | unconfirmed | public profile API read failed (incomplete response); not estimated |
| Speedbot / Subnano orders | unconfirmed | not measured in this sweep (sales-track owned); not estimated |

Read-out: audience is effectively zero on GitHub (0/0/0) and minimal
on Nostr (2 observed followers, 6 observed reactions, 0 zap
receipts), so any T+7 growth above these numbers is attributable
signal, and flat counts confirm the funnel is not converting yet.
