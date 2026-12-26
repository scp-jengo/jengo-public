---
title: Reviewing an experiment verdict - re-derive the absence-of-incident claim from origin, and tell a rotation from a truncation
source: JengoWork task 5853 (experiment-gate nag for 2026-09-14-rule31-verify-zero-deletions-shared-append), review session 2026-10-19
type: pattern
date_integrated: 2026-10-19
tags: [experiment-gate, rule-31, review, git, shared-logs, verdict, rotation, crlf]
relevance_to_jengo: The experiment gate closes a nag the moment a verdict line with the proposal's payload.id exists, so the verdict text is the only quality check there is. A reviewer can re-derive it in a few minutes from git.
---

# Reviewing an experiment verdict (no PR, the deliverable is a JSONL line)

## What the task looked like
A producer session appended `session.experiment_verdict` (verdict `worked`, moderate confidence) for Rule 31
("verify zero deletions after any shared-log append") and pushed it. Review seat = falsify the evidence line.

## Method that worked (about 10 minutes, no checkout needed)
1. **Machine check first:** the verdict commit (`git show --numstat <sha>`) is +N/-0, exactly one verdict line carries the
   proposal's `payload.id` (the gate, `ExperimentGateService.FindStaleProposals`, matches verdicts to proposals by ordinal id equality over every
   `events/*.jsonl`). Verify on **origin/main**, not the shared local clone - that clone is diverged (ahead 572 / behind 1572 on
   2026-10-19), so counts taken there describe a different history.
2. **Re-derive the "no truncation reached origin" claim:** one `git log origin/main --since=<proposal> --numstat -- <the four logs>` dump
   (takes ~2.5 min on this repo, write it to a file once), then aggregate per commit in Python. 3180 commits in the 35-day window;
   41 had >= 20 deleted lines.
3. **Re-run every big-deletion commit with `git diff --ignore-cr-at-eol --numstat <sha>~1 <sha>`.** 37 of the 41 drop to 0 real
   deletions (pure CRLF/LF flips: add count ~= delete count).
4. **The remaining pure-deletion commits are rotations, not truncations - prove it, do not assume it:** `git show --name-status <sha>`
   shows `R100`/`R099` of `logs/reflection.log.md` to a dated archive file (09-15, 09-21, 10-11). The odd one (10-07, 19 add / 7869 del, message says "restored after rotation")
   has no rename: diff `sort -u` of the old file against `sort -u` of (new file + the two archives added in the same commit) with `comm -23` -> 0 lines lost.

## Findings about the verdict (APPROVED, review_confidence 74)
- Core claim holds: no truncation of the four shared logs reached origin in the window.
- Evidence-line details that did not reproduce: "5198 commits" (origin/main 3180, diverged local HEAD 2263), "one rotation on 10-09" (there were about
  four content-preserving rotations/resets), and the "session 4550 caught swept-in files" example (4550's reflection entry says routine; 4645 is confirmed).
- Structural limit of the verdict: it is an absence-of-incident finding with no control group, and Rule 31's own tell (deleted-line count) false-alarms on
  rotations and CRLF flips, so "worked" cannot be separated from "the incident class simply did not recur". Moderate is the right label.
- Not worth an append-only correction line: details wrong, conclusion intact. A correction is for a changed verdict.

## Reuse
- For any `experiment_verdict` review: steps 1-4 above; always name which ref the counts came from.
- Rule 31 as written would flag every `logs/reflection.log.md` rotation (a rename shows as a full-file deletion in `--stat` of the old path). Worth a one-line note in the rule that
  `git show --stat -M HEAD` plus `--ignore-cr-at-eol` is the right read. Not changed here (harness edits need their own experiment_proposed event).
- Host note: C: had 99 MB free during this session (git clone of the knowledge repo failed with "No space left on device"); the knowledge write was done
  with git plumbing (temp index, `commit-tree`) from objects already present in the local clone, no working-tree changes.
