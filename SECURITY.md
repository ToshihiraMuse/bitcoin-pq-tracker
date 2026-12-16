# Security policy

This repository is documentation plus small stdlib-only Python scripts
(`scripts/`). It runs no service, holds no funds, and never asks for a seed
phrase, private key, passphrase, or account credential — here or anywhere
else. The only payment identifiers it publishes are the public support
identifiers in [README.md](README.md), `services.json`, and `FUNDING.json`.

## What counts as a security issue here

- A script in `scripts/` that could execute untrusted input, write outside
  the repository, or leak data when run as documented.
- A substituted or misleading support identifier, link, or feed entry that
  could misdirect a tip or a reader (for example, an address in
  `services.json` that disagrees with README).
- A secret accidentally committed to this repository, or personal data
  published in an issue, digest, or timeline entry.
- An account or site impersonating this tracker to solicit seed phrases or
  "PQ migration" payments. We cannot take down third-party accounts, but
  reports let us warn readers in [TIMELINE.md](TIMELINE.md) and the FAQ.

## What is not a security issue here

- A factual error in the tracker: file it as a correction instead — see
  [CONTRIBUTING.md](CONTRIBUTING.md) for the evidence standard (primary
  source, date, reproducible numbers).
- A vulnerability in a wallet, signer, or other third-party product:
  report it to that vendor. Link it here only if it changes a dated PQ
  status claim.
- A cryptanalysis result about secp256k1 or a PQ scheme: that is a new
  development for the tracker (use the New development template), unless
  the details would endanger holders if published immediately — in that
  case use the private route below and say so.

## How to report

1. Preferred: GitHub private vulnerability reporting — the repository's
   **Security** tab, "Report a vulnerability", if that option is shown.
2. If that option is not shown, open a regular issue titled
   "Security report — private channel requested" containing **no details
   and no secrets**, and a private channel will be arranged from there.

Include: what is affected (file, script, identifier, or impersonating
account), how to reproduce it with redacted inputs, and what a reader or
tipper could lose. **Never include a seed phrase, private key, passphrase,
or credential in a report** — redact logs and screenshots before sending.

There is **no bug bounty** for this repository; reports are credited in
[TIMELINE.md](TIMELINE.md) by GitHub handle unless you ask not to be named.

## Response and disclosure

Reports are triaged during the daily check (see
[WEEKLY-UPDATE.md](WEEKLY-UPDATE.md)). A confirmed issue that could mislead
or endanger readers is fixed or warned about as soon as it is verified,
ahead of the weekly digest; the timeline records what changed and when.
Please allow a fix or warning to land before publishing details that would
let others exploit the issue.

## If you exposed your own secret

If you posted a seed phrase or private key anywhere public — including an
issue here — treat it as compromised: move any funds it controls to a new
wallet created on a clean device, and do not reuse the exposed secret.
Deleting the post does not un-expose it. No legitimate migration, support
process, or correction process will ever ask for it again.

## Verifying support identifiers

Support identifiers change rarely and never by direct message or social
post alone: a genuine change is committed to README.md, `services.json`,
and `FUNDING.json` together (the consistency checker fails if they
disagree) and noted with a date in [TIMELINE.md](TIMELINE.md). An address
that appears only in a DM, reply, or look-alike account is not ours —
do not send to it, and report it via the route above.
