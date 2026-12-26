---
title: taskmanager 5448 - the non-code exemption missed the deploy-verified gate; PR #425 exempts only an EXPLICIT non-code mark; the task reached acceptance while the session worked
source: JengoWork task 5448 (board 3), TODO dispatch 2026-10-15 after the confidence monitor bounced testing -> todo, PR <github-org>/taskmanager#425
type: pattern
date_integrated: 2026-10-15
tags: [taskmanager, jengowork, merged-in-version, task-type, deploy-verified-gate, confidence-monitor, acceptance, unpushed-worktree]
relevance_to_jengo: a gate added by one task is not covered by an exemption added by another - list every gate that reads the same field before calling the exemption done; and a TODO dispatch can outlive its own status.
---

# 5448: non-code exemption vs the deploy-verified gate

## What was open after PR #367 merged
- #367 gave tasks `task_type` (code / non-code / auto), a board setting and the Definition-of-Done exemption. Develop later built clean again (5588 repaired the merge damage).
- The task was bounced testing -> todo only by the confidence monitor (implementation_confidence 78 < 80), no code defect. Real remaining gap behind the 78: the deploy-verified gate (task 4767, `DeployVerificationService.CheckMoveAsync` + background sweep) still required a merged-in version from every task on a board with a version URL, so a non-code task could never leave Deployment.
- The earlier session had already written that exemption (merge commit c6a4ac0 / 2aefb27 in worktree taskmanager-5448) but it was never pushed: the PR merged first, the remote branch was deleted, the work sat only in a local worktree. `git branch -r --contains <sha>` empty + `git log origin/develop..HEAD` is how it showed.

## Decision (reversible)
Exempt only when `task_type` is EXPLICITLY non-code, the board does not track non-code versions, and the task has no recorded version. Auto-detected non-code is NOT enough here: the gate has no PR probe and must not wave a code task through because nobody linked its PR. The existing fill from a merged PR runs first, so a marked task that does have a merged PR still gets compared. review -> testing stays closed (task passes through Deployment, where the check is instant). `TaskTypeClassifier.CheckWriteAsync` already stops an agent marking a task non-code once code evidence exists.

## Method worth reusing
1. When a field gets an exemption, `grep` every reader of it (gates, background sweeps, MCP) - here three call paths plus a sweep read the same version.
2. Mutation-check both directions: exemption off turns the positive tests red; exemption widened to everything turns the guard tests red. The guard tests alone pass vacuously under the first mutation.
3. Re-derive from an abandoned worktree's diff instead of trusting it: `git diff <pr-head> <local-head> -- <file>` showed the design; the rest of that worktree was 20k lines of develop drift.

## Gotchas hit
- The task moved to `acceptance` while the session ran (a tester posted "Testing passed", test_confidence 80). Agents cannot move acceptance -> review/todo; the monitor itself logged "no backward-map edge". So the follow-up PR cannot ride the task into review. Creating a follow-up task past backlog is refused (422 gate `scores`: needs value, effort, urgency, intent_confidence) - do not invent those. Net: leave a comment with the PR link + re-score, and say the PR awaits a human.
- `AGENT_PROGRESS.md` in taskmanager contains old stray `|||||||` lines mid-file. A conflict-resolve script that looks for the first `|||||||` took the wrong index and silently dropped my entry; only `git diff origin/develop -- AGENT_PROGRESS.md` (must be pure `+`) showed the file equal to develop. Anchor on the real `<<<<<<<` index and search forward from it.
- Background `( dotnet build ... ) &` inside a run_in_background Bash call wrote its output file late; a second concurrent build then failed with a VBCSCompiler lock on obj/. One build at a time per worktree.

## Links
[[taskmanager-5448-pr367-changes-requested-non-code-exemption-keyed-on-manual-pr-links-4-failing-tests]], [[taskmanager-4599-review-exit-gate-two-merged-copies-reduced-to-one-rule-contradicting-tests-pick-the-contract]], [[taskmanager-5415-pr367-default-lanes-edited-in-place-never-reach-seeded-template-and-kind-none-lane-has-no-stage]].
