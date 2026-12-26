---
title: Reviewing an experiment-gate verdict - re-derive the baseline split, and know that the gate's path axis is a blunt per-file allow
source: task 5764 (review of the `worked` verdict for 2026-09-07-experiment-gate-target-must-be-bare-path), 2026-10-18
type: pattern
date_integrated: 2026-10-18
tags: [experiment-gate, verdict-review, event-log, jengo-agi, ExperimentGateService, baseline, attribution]
relevance_to_jengo: any session that writes or reviews a session.experiment_verdict, and anyone reading "no gate flag since X" as proof that proposal hygiene improved.
---

# Reviewing a `worked` verdict: numbers vs. attribution

## What the review found
The verdict ("6/27 non-bare before, 5/59 after, 91.5% bare") re-derived exactly from origin's
`events/session.jsonl` - but only with the split at the **rule's own proposal event** (ts 13:25Z on
2026-09-07), not at the rule **commit** (f1106e9, 2026-09-06T23:12Z). The six "before" misses are
task 2538's own batched backfill events, stamped 13:00-13:10Z, i.e. AFTER the commit by clock time.
Cut at commit time instead and it reads 0/14 before, 11/73 after (broad definition: repo prefix,
parenthetical suffix, brace list).

Organic proposals before the rule were already 18/18 bare. So the rule's incremental effect on
organic sessions is unmeasurable (ceiling effect), and it did not stop the prohibited forms from
returning: 3309 and 4550 used `jengo-system-private/<path>` (the exact form the rule bans), 4761 and
4822 appended a `(...)` suffix (latest 2026-10-17). `worked` is defensible on "bare paths are now the
norm and the gate resolves everything"; `unknown` is equally defensible on attribution. Only a
`failed` verdict is projected into REJECTED_EXPERIMENTS.md, so the choice between the two is
low-stakes.

## How `HasMatchingProposal` really matches (jengo-agi Services/ExperimentGateService.cs)
- sha axis: `commit.Sha.StartsWith(p.Commit)`. A comma-joined multi-sha `refs.commit`
  (`a1b2c3d4,e5f6a7b8,...`, used by task 2538's batch events) can NEVER prefix-match a single sha, so
  those proposals resolve only through the path axis.
- path axis: `string.Equals(harnessPath, p.Target)` against ANY proposal ever written for that file.
  It is a per-file allow, not a per-commit match: simulating the gate over the 57 harness commits in
  jengo-system-private since 2026-09-07 gave 0 unmatched, but 5 of them matched ONLY through an older
  proposal for the same file (e.g. 35274460 via task 1117's `rules/zero-tolerance.md` proposal;
  3874501d via task 1824's `CLAUDE.md`). Once any bare-path proposal exists for CLAUDE.md,
  skills/clickup-refinement.md or rules/zero-tolerance.md, an unproposed commit to that file is never
  flagged again.
- Consequence: "no harness-commit gate flag since 2026-09-08" (last: task 2981, a genuinely missing
  proposal, not a path mismatch) is weak evidence of good proposal hygiene. It is also the bare-path
  rule that makes the permissive path match possible.

## Do not conflate the two gate task paths
Task 5357 (testing, 2026-10-12) found the verdict-nag creator filed tasks without a status/scores and
so likely 422'd from 2026-09-08 on. The harness-commit flag path (task 2585: refined + scored) is a
different creator and was unaffected. "No `[experiment-gate]` task since 09-08" is therefore noise for
the nags and only real for the harness-commit flags.

## Reusable check list for a verdict review (event-log tasks have no PR)
1. Verify on ORIGIN, not the local knowledge clone (it is ahead 667 / behind 1477 and the gate reads
   that local clone - see experiment-gate-ecc-instinct-layer-verdict-failed-approved-host-confound-gate-reads-diverged-clone-5741.md).
   Expect exactly one proposed + one verdict line for the id.
2. Re-derive the before/after counts from the raw stream, then ask which instant the split is taken
   at (commit time vs the proposal event) - they differed by ~14h here and moved 6 misses across the line.
3. Compute the ORGANIC baseline separately from the motivating incident's own batch.
4. For "the gate no longer flags X": run the gate's matching function over the real commit list and
   count which axis resolved each commit (script: both axes, per commit) instead of reading flag history.

## Cross-links
- experiment-gate-merge-commit-sha-citation-mismatch-2538.md (the incident that produced the rule)
- experiment-gate-first-real-proposed-verdict-pair-1117.md
- experiment-gate-ecc-instinct-layer-verdict-failed-approved-host-confound-gate-reads-diverged-clone-5741.md
- Possible gate follow-up (not filed): make the path axis require the proposal to be newer than the
  previous commit to that file, or make multi-sha `refs.commit` split on commas.
