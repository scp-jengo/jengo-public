# Experiment 2026-09-06-ecc-hook-extension-layer: verdict `unknown` - the block half never ran, the warn half left no trace

**Task:** 5740 (JengoWork board 1), 2026-10-18. Gate flag: `experiment_proposed` at
`events/session.jsonl:1206` had no `experiment_verdict` after 5+ sessions.

## What was judged

The proposal (commit `1320787`, target `rules/hook-patterns.json`) had two halves:
1. warn-only findings appear in sessions during the first week, with zero false-positive blocks;
2. after the warn->block flip, `--no-verify` and secret-literal commits are structurally impossible.

## Findings

- **Half 1 is plausible but unauditable.** `engine/jengo_hook_checks.py` returns findings and
  `engine/wishmaster_hook.py` prints them to stderr (`JENGO HOOK WARNING [check/id]`). Nothing
  is written to disk, so no session can later prove a warning fired. The only recorded evidence
  is a reflection-log audit (R35, 2026-09-11): one false positive, a payload-encoding issue,
  already fixed. "Zero false-positive blocks" is trivially true while everything is warn.
- **Half 2 never executed.** The flip commit `94d7e8d` (standard `precommit_quality` +
  `secrets_in_content` warn -> block) lives only on branch `config/ecc-flip-standard-to-block`,
  PR #19 on `<github-org>/jengo-system-private`, still OPEN on 2026-10-18, 38 days after it was
  opened on 2026-09-10 with "do not merge before 13-09". `main:rules/hook-patterns.json`
  `profiles.standard` is still warn/warn/warn. The engine reads that file at hook time, so a
  merge alone would activate the block - no deploy needed.
- **The open loop closed itself.** `OPEN_LOOPS.md:248` ("ECC flip PR #19: merge op 13-09") is
  ticked `[x]` with `gesloten:2026-09-24`, i.e. the nudge window expired. The PR was never merged.

## Why `unknown`, not `failed`

`failed` projects into `knowledge/REJECTED_EXPERIMENTS.md` and marks the approach a dead end.
Nothing about the mechanism failed: the merge simply never happened. `worked` would claim an
effect (blocking) that has never been live. Same call as task 2538's `exp-1638-css-swap-verify`.

## Reuse

- A warn-only observation period is only auditable if warnings are persisted (a JSONL line per
  finding with ts, check id, tool, session). Add that before the next rollout of this kind.
- An experiment whose decisive half is a human merge needs the PR link in the proposal and an
  open loop that does not auto-close on a nudge counter while the PR is still open.
- Before a hook-profile experiment gets a verdict, check the *effective* config on `main`, not
  the planned one in the reflection log: three logs from 2026-09-11..15 say "flip planned",
  none say "flip merged".

## Open decision for the owner

Merge PR #19 (flip standard to block for `precommit_quality` + `secrets_in_content`), close it,
or keep warn. Not decided by this session. The warn->block flip also needs the findings log
above, otherwise the "zero false positives" condition can't be re-checked before merging.

## Closing a no-code verdict task (status ladder, board 1)

The gate text says "then close this task", but an agent cannot reach `testing` for a verdict-only
task: `PUT status=testing` returns 422 `review_confidence` (repairable) and then 422
`completion_evidence` / missing `merged_pr`, which cannot be repaired without a code PR. `feedback`
and `needs input` both need a leading `**What I need from you:**` comment (gate `input_summary`).
So: if the verdict leaves a real human decision (here PR #19), post the A/B/C ask and use
`needs input`; if it leaves none, expect the task to rest at the nearest lane that accepts it.
