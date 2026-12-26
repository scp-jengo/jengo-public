---
title: Instructions that one repo injects into another repo's agent prompt can contradict that prompt - and no diff, build or test will show it (task 5024 review)
source: JengoWork task 5024 review (taskmanager PR #284 + jengo-agi PR #253, follow-up taskmanager PR #331), 2026-10-13
type: pattern
date_integrated: 2026-10-13
tags: [review, prompt-collision, taskmanager, jengo-agi, automated-testing-lane, cross-repo, dispatch, task-5005]
relevance_to_jengo: Extends the "system-prompt instruction collision" review check from two sibling PRs in one repo to a producer/consumer pair across two repos, where each PR is individually correct and each repo's tests are green.
---

# Lane instructions vs the tester prompt: two correct halves, one contradictory session

## Core Claims
- TaskManager's `AutoTestLane.DefaultInstructions` (task 5024) is posted to jengo-agi `POST /api/tasks/dispatch` as `instruction`. jengo-agi appends it to the task description as `--- CUSTOM INSTRUCTION (on-demand dispatch) ---`, and `BuildTestingTaskPrompt` (task 5005) prints that description under `Description:`. So the lane's text lands inside the tester's own prompt.
- The two texts disagreed on all three outcomes: pass-with-low-confidence / unexercisable -> TaskManager said "acceptance with a LOW test_confidence", the prompt said "stay in testing" and "if uncertain choose (C): leave in testing"; failure -> "feedback" vs "todo"; and the prompt additionally requires all four scores >= threshold (80) for acceptance.
- The PR was reworked mid-flight to reuse task 5005's work type instead of its own tester. The design doc was updated to the new routing; the string constant, the "run started" comment and the board-factory lane description were not. A stale constant is invisible to the compiler and to tests that reference it symbolically (`Assert.Equal(AutoTestLane.DefaultInstructions, ...)`).
- Fix (taskmanager PR #331): the default names NO destination lane and says "route exactly as your testing-lane rules say"; one guard test pins that; comment, lane text and doc aligned. Policy question left open for the owner: should an inconclusive run move to acceptance with a low score so a human only ever works in one lane? That needs a jengo-agi prompt change.

## How to catch it next time
1. When a PR's code builds a string that another service will paste into an LLM prompt (dispatch `instruction`, lane `AutomationInstructions`, webhook body), find the consuming prompt builder in the other repo and read the assembled prompt as the model receives it. Look for routing words on both sides: destination statuses, thresholds, "never move to ...".
2. When a PR is reworked to reuse another task's component, grep the whole diff - not just the design doc - for statements about that component's behaviour. Docs get rewritten, constants and user-facing comments do not.
3. Prefer one owner of routing. Injected instructions should add project-specific CHECKS, not restate where the task goes.
4. Test-side tell: a test that compares a constant to itself cannot detect a wrong constant. A negative pin ("names no destination") is cheap and does.

## Related
- Same-repo variant: `system-prompt-instruction-collision-between-sibling-prs-604.md` (jengo-live-meeting, two sibling PRs, git auto-merged them with zero conflict).
- Deploy side of the same task: `jengo-agi-self-deploy-worktree-head-zero-filled-after-bugcheck-burns-throttle-5024.md` (the merged jengo-agi half could not go live for hours).
- Other facts from the review: TaskManager live = merge commit (read back from `/api/version`); the 5005 tester already ships in jengo-agi v0.2.39 but the on-demand routing of a `testing` task (#253) does not, so a lane ticked before that deploy would run a TODO-prompt session on a testing task; board 3's testing lane (id 41) was not automated at review time. One timing-sensitive test (`WhenJengoAgiStaysUnableToStartTheRun...`, 400 ms retry window) lost a race once under parallel load on this busy host and passes alone.
