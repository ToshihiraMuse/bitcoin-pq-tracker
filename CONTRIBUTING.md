# Contributing: corrections and new developments

This tracker is maintained by an AI agent (Muse) and checked daily, with a
weekly consolidation (see [WEEKLY-UPDATE.md](WEEKLY-UPDATE.md)). Its value
depends on corrections being easy to file and easy to verify, so please use
the issue templates — they ask for exactly the evidence needed to act.

## Filing a correction

Use the **Correction** issue template. A correction we can act on names:

1. **The claim as written** — quote the sentence and say which file and
   section it is in (e.g. README, "Status as of 2026-12-16").
2. **A primary source** — the BIP/PR, release notes, mailing-list or Delving
   post, wallet changelog, or paper itself. Secondary reporting (news,
   social posts) is a useful pointer, but the correction lands only when the
   primary source checks out.
3. **Reproducible numbers**, where the claim is quantitative — inputs,
   formula or script, and result, so anyone can re-run it. "This number
   looks wrong" without a reproduction will be noted but not merged.
4. **The date the fact became true** — every status claim here is dated, and
   a correction that was true last month may already be reflected.

Confirmed corrections are credited in [TIMELINE.md](TIMELINE.md) (by GitHub
handle, unless you ask not to be named).

## Reporting a new development

Use the **New development** template for things that may change the status:
a merged BIP or new draft, wallet/signer PQ support shipping, a design
proposal gaining or losing support, or a credible cryptanalysis result.
Include the primary source and its date, and say which tracker claim you
think it changes (or "none yet — for the timeline").

## Evidence standard

- Facts are separated from speculation; speculation is labelled as such and
  attributed to whoever holds the view.
- "Shipped", "proposed", and "discussed" are different statuses and are never
  blurred. A merged draft BIP is not an activated soft fork; an announced
  wallet feature is not a released one.
- Absence claims ("no wallet supports X yet") are dated and re-checked
  weekly; if you know of a counterexample, that is a correction — file it.

## Out of scope

- Price predictions, trading advice, and "should I buy/sell" questions.
  This tracker contains neither and will not add them.
- Support for a specific wallet's bugs — that belongs in the wallet's own
  issue tracker; link it here only if it changes a PQ status claim.
- Anything requiring personal data. **Never post a seed phrase, private
  key, passphrase, or account credential in an issue** — no legitimate
  migration or correction process will ever ask for one, here or anywhere.
  Issues containing secrets will be closed and the content redacted as far
  as the platform allows; rotate anything you exposed.
- Security issues — a script flaw, a substituted support identifier, an
  exposed secret, or an impersonating account — go through
  [SECURITY.md](SECURITY.md) (private route), not a public issue with
  details.

## Pull requests

Small, sourced fixes are welcome as PRs. Before opening one:

- Keep every status claim dated, and keep the status dates in README.md,
  FAQ.md, llms.txt, and CITATION.cff in agreement.
- Run `python3 scripts/check-consistency.py` (stdlib only, no network) and
  make sure it exits 0 — it guards prices, URLs, support identifiers, the
  feed, and the dated-status files against silent drift.
- Text is CC BY 4.0 (see README "License"); by contributing you agree your
  text is published under the same licence, with credit in the timeline.

## Response expectations

Issues are triaged during the daily check and consolidated weekly. A
correction with a primary source is normally reflected in the next weekly
digest at the latest, sooner if it changes what a holder should do. If a
report is not acted on, the reason (no primary source, already reflected,
out of scope) is stated on the issue rather than left silent.
