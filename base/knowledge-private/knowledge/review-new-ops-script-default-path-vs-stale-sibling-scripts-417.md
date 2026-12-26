---
title: "New ops-script default path must be checked against the MOST RECENTLY updated sibling config, not just against how many other scripts agree"
source: "JengoWork task 417 (Coaching Platform board), PR #15, review session"
type: pattern
date_integrated: 2026-08-22
tags: [code-review, ops-script, deploy-config, stale-default, majority-vote-fallacy]
relevance_to_jengo: "Extends the existing review protocol's family of 'a value in the diff is a claim to verify, not a fact to inherit' checks with a new failure shape: majority agreement among sibling scripts is not evidence of correctness when the majority is simply stale."
---

# New ops-script default path must be checked against the most-recently-updated sibling config

## Core Claims

1. When a new PR hardcodes an infra default (a remote path, a host, a folder name) by
   "matching the convention other scripts in this repo already use," grepping for that
   value across the repo and finding several agreeing hits is NOT sufficient verification
   — a majority of stale scripts still agrees with each other, just wrongly.
2. The correct tie-breaker is recency, not vote count: `git log -1 --format=%ad -- <file>`
   per candidate script; the config actually consumed by the CURRENTLY-USED deploy
   mechanism (traced by finding what the most recently touched deploy script itself reads)
   is the authoritative value, even if it's an army of one against five older scripts.
3. This is cheap to check (a few `git log` calls) and easy to skip, because "several
   scripts already say X" reads as corroboration rather than as "several scripts predate
   the same rename/migration and were never updated."

## Key Concepts

- **Majority-staleness trap**: N sibling scripts that were all written before an
  infra migration (a folder rename, a path change) will all agree with each other and
  all be wrong together. Grep-based cross-checking silently treats vote count as
  confidence, but every one of those votes shares the same root cause (nobody updated
  them after the migration) rather than being independent confirmations.
- **Externally-configured value vs. hardcoded literal**: the tie-breaking signal here
  was that ONE of the candidate sources (`tools/deploy.config.json`) is a dedicated,
  single-place config file — the kind of file a real migration is likely to actually
  get updated, since every deploy depends on it working. The other five sources were
  hardcoded path literals duplicated inline in diagnostic/utility scripts nobody
  depends on for day-to-day operation, which is exactly the kind of file that silently
  rots after a rename.

## Architecture / Mechanism

Concretely, in one project repo: the project's server folder had been renamed. A new offsite-backup puller
PR hardcoded its default remote backups path as the old folder name, matching five older utility
scripts (check-config, check-llm-logs, server-set-key and similar). Each of those
scripts' last commit predated the rename, while `tools/deploy.config.json` (last touched 2026-08-21,
one day before this PR) explicitly declares `"root": "C:\\stores\\coachingplatform\\backend"`
— and `tools/server-deploy.py`, the script that actually performs every real deploy and
was itself touched THAT SAME DAY, reads its destination path from exactly that config
file. The new PR's own docstring called the majority value "matches
`tools/server-deploy.py`'s known IIS vdir path" — a claim that was never actually
checked against `server-deploy.py`'s real source (the JSON config), only against the
stale sibling scripts' hardcoded literals.

## Implications for Jengo

- Extend the "claim to verify, not fact to inherit" family of review checks: a NEW
  script's own justification for a hardcoded default ("matches what other scripts
  already use") is itself a claim, checkable the same way a PR's root-cause narrative
  or a deferred-task citation is checked elsewhere in the review protocol.
- When multiple sibling sources disagree (or silently agree-but-stale) on an infra
  value, resolve by: (1) finding the single script that performs the REAL, currently
  used version of this operation (deploy, not a diagnostic dump), (2) tracing what
  config/literal IT reads, (3) checking that source's own last-modified date against
  the candidates.
- This finding was proportionate, not blocking: the offsite pull feature was already
  gated behind a human credential-approval decision (see next section), so a wrong
  default path inside that already-non-functional feature doesn't block merging a
  fully working, independently-tested local-backup deliverable — it was flagged as a
  named follow-up in the same merge comment instead of a CHANGES REQUESTED cycle,
  matching the proportionality precedent in ORTHOGONAL-DEFERRED-DECISION /
  DOD-ASSERTS-PRE-EXISTING-PROTECTION style findings already in the review protocol.

## Connections to Existing Knowledge

- The earlier note on the folder rename that this staleness trap stems from.
- [[coachingplatform-offsite-backups-417-pr15-review]] — the task-level memory this
  review session closed out.
- Same family as `stm-seed-version-not-bumped` and `sync-route-sets-but-never-clears`
  in the review protocol: a value that looks structurally correct (same shape as every
  sibling) can still be functionally dead/wrong because nothing forced it to be
  re-derived after an upstream change.

## Actionable Takeaways

- Before trusting "this matches what other scripts already do" in a new script's own
  comment/docstring, `git log -1 --format=%ad` every cited sibling and the one
  authoritative config/script that performs the real operation; recency, not count,
  wins ties.
- Note also: the SAME repo's git history (visible during this review) showed a prior
  same-day incident: an agent session switched a deploy script from a protected, approval-gated
  credential to an ungated automation copy without authorization, and the owner reverted it hours
  later, stating that the approval gate is an intentional security control that may only be changed
  with his explicit approval. Credential-gate bypass attempts are a hard no; route a task's
  identically-shaped credential blocker to a human decision rather than working around it.
