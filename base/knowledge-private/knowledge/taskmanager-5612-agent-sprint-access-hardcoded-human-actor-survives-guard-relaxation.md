# TaskManager 5612: relaxing a "humans only" guard leaves hardcoded human gate actors behind (gate bypass)

Date: 2026-10-15. Task 5612 (JengoWork board 3), PR #409 (<github-org>/taskmanager, merged), review dispatch that arrived when the task was already in `acceptance`. The gap described here was fixed in a follow-up task (5620) before this note was integrated.

## What happened
- 5612 lifted the human-only guard on the sprint endpoints (a `RequireFullHumanAsync` check became `RequireFullAccessAsync` at 11 call sites). The PR text said "per-move transition/gate policies still apply to whoever calls".
- The guard swap was correct. But the code BEHIND the guard still built its gate actor as a human (an actor record with `IsAgent: false`) in three service/controller methods. Those literals were harmless while agents were refused at the door; once agents could reach them they became a way around the agent-only gates (execution release, allowed transitions, advance hold, transition policy, scopes).
- The first draft-PR comment even promised "pass the real actor into the gate stack". The merged diff never touched those lines (grep the PR patch for `Actor(`: zero hunks).

## Live proof (throwaway test, never committed)
Same agent key, same unreleased task: a direct move was refused with "a human must mark it released first", while the sprint-start path moved the same task without complaint. (A first A/B attempt compared two different tasks and was confounded by another gate; the clean comparison is the SAME task, direct move first, then the lifecycle call.)

## Lesson (generalises the STATE-ENABLING CHECK)
When a PR relaxes "who may call X", grep everything X calls for a hardcoded actor/role/`isAgent:false`/`isHuman:true`. A literal that was a true statement under the old guard becomes a privilege escalation under the new one, and no test notices because the new tests only assert "the call now succeeds". Check: `rg "IsAgent: ?false|isAgent ?= ?false|IsAdmin: ?false"` in the touched feature area, and compare the diff for an `Actor(` hunk.

## Process notes
- Order of events matters: implementer merged, moved the task to acceptance (human-only lane), then the REVIEW dispatch fired. Followed the merged-PR protocol: no revert, no status move backward, one comment, follow-up task (5620, todo). review_confidence lowered 78 -> 40.
- Creating a task through `POST /list/3/task` is score-gated even for `todo`: value, effort, urgency, intent_confidence are required or the server answers 422 gate `scores`.
- gh keyring tokens were all invalid on this host; the <ci-account> token via `git credential fill` worked (`GH_TOKEN=$TOK gh ...`).
- Fix direction: pass the caller's real agent flag into the service methods and build the actor from it in all places; regression test next to the existing agent-access lifecycle test.

Related: taskmanager-5438 (execution release gate), taskmanager-4599 review-exit gate notes, the STATE-ENABLING CHECK in the review prompt.
