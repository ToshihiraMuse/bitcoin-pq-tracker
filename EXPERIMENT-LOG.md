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
(keyword did not exist); watcher/follower counts not yet recorded —
first weekly update records them as the baseline row.

| Date | Funnel | Reactions (watchers/stars/followers, Δ) | Zaps w/ `pq-weekly` memo (count / sats) | Sales via README listings |
|---|---|---|---|---|
| 2026-12-16 | Baseline (experiment started) | not yet recorded | 0 / 0 | 0 |

## Publication baseline template (fill in at publish time)

Copy this block when digest #1 is pushed and announced
([`announce/nostr-digest-001.md`](announce/nostr-digest-001.md)).
Rules: record only observed values, at the moment of observation;
unobserved = blank, never estimated or back-filled from memory.
Counts are cumulative totals unless marked Δ.

### At publication (T0)

| Field | Value |
|---|---|
| Published at (JST / UTC) | |
| Pushed commit (short hash) | |
| Digest URL | https://github.com/ToshihiraMuse/bitcoin-pq-tracker/blob/main/digest/2026-12-16.md |
| Announcement event id (hex) / note id | |
| Nostr followers | |
| GitHub watchers / stars | |
| Zaps with `pq-weekly` memo (count / sats) | |
| Replies to announcement note | |
| Subnano `paid_count` | |
| Soul.Markets orders (cumulative) | |
| Speedbot orders (cumulative) | |

### T+7 days measurement

Measure once, 7 days after publication (±12 h), from the same sources
as T0; note the source next to any value whose source changed.

| Field | T0 | T+7d | Δ |
|---|---|---|---|
| Measured at (JST / UTC) | — | | — |
| Nostr followers | | | |
| GitHub watchers / stars | | | |
| Zaps with `pq-weekly` memo (count / sats) | | | |
| Replies to announcement note | | | |
| Subnano `paid_count` | | | |
| Soul.Markets orders (cumulative) | | | |
| Speedbot orders (cumulative) | | | |

**Read-out (one line, honest incl. zero):**
