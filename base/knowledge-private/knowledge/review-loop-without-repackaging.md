---
title: Review loop — todo-agent re-submits same PR without acting on reviewer recommendation
source: ClickUp task 869dfmwn6 watchdog session 2026-05-28
type: failure-pattern
date_integrated: 2026-05-28
tags: [jengo-agi, agents, reviewer, todo-agent, prompt-gap, watchdog]
relevance_to_jengo: Identifies a repeatable loop class that the watchdog must break by doing the recommended remediation itself rather than just re-flagging it.
---

# Review loop without re-packaging

## Core Claims

1. When a reviewer agent posts CHANGES REQUESTED with a concrete remediation that requires **non-code action** (cherry-pick, split PR, rebase, open a new PR), the todo-agent often returns the **same PR** to review unchanged.
2. The reviewer then re-fires the same verdict on the same HEAD SHA. Status oscillates `review ? todo ? review ? todo`. The watchdog's 4-strike trigger eventually fires.
3. Root cause: the todo prompt treats "task back in todo" as "implement more code", not "execute the reviewer's packaging instructions". When the fix is approved-on-merits but the PR shape is wrong, the next agent has no scripted path.

## Concrete instance (ClickUp 869dfmwn6)

- PR #521: 25 commits, one of which (`953e204`) is the task fix. Other 24 = unrelated scope (ProfileController, image-gen, content-calendar, docs, scripts).
- Reviewer #1 (13:49): CHANGES REQUESTED ? "cherry-pick 953e204 onto fresh branch off develop HEAD"
- Re-review #1 (13:54): same verdict, same HEAD
- Re-review #2 (13:56): same verdict, same HEAD, notes PR #519 has now merged so the conflict is permanent
- Watchdog (~14:00): cherry-picked 953e204 onto `fix/869dfmwn6-stale-job-clean`, opened PR #527, closed #521

The reviewer was correct all four times. The todo-agent was the broken link.

## Diagnostic signature (how to recognise this loop quickly)

- Reviewer comments contain explicit packaging verb: "cherry-pick", "rebase", "split", "open a new PR", "supersede"
- `gh pr view <N> --json headRefOid` returns the **same SHA** across multiple review cycles
- `gh pr view <N> --json mergeable` = `CONFLICTING`
- PR commit count is much larger than task scope would predict (>5 commits for a 2-hour fix)

## Watchdog remediation (do this, do not just describe it)

1. `git fetch origin --prune`
2. `git checkout -b fix/<task-id>-clean origin/develop`
3. `git cherry-pick <task-commit-sha>`
4. `git push -u origin <new-branch>`
5. `gh pr create --base develop --head <new-branch> --title ... --body "Supersedes #<old>"`
6. `gh pr close <old> --comment "Superseded by #<new>"`
7. ClickUp: status ? `review`, post `[WATCHDOG]` comment with new PR URL **and** new HEAD SHA
8. Stash/restore any uncommitted work in the base repo before/after

## Implications for Jengo

- The todo-agent prompt (`BuildTodoTaskPrompt` in `AgentCoordinator.cs`) needs a branch for "task back in todo with packaging-only feedback":
  - Detect when the LAST reviewer comment contains packaging verbs (cherry-pick / split / supersede / rebase) AND the task commit is approved-on-merits
  - In that case, execute the packaging operation rather than re-implementing
- Watchdog must perform the action, not just diagnose. A `[WATCHDOG]` comment that says "the reviewer is right, please cherry-pick" produces a 5th loop, not a fix.

## Connections to Existing Knowledge

- [[squash-merge-commit-bundling]] — adjacent failure: one PR carrying too many concerns
- [[pr-branched-from-pre-fix-silent-revert]] — adjacent: branch off the wrong base ? silent revert
- [[todo-task-content-licensing-blocker-and-duplicate-prs]] — adjacent: duplicate PR confusion
- [[autoblock-defeated-by-inflight-agents]] — adjacent watchdog/loop-guard interaction

## Actionable Takeaways

1. Update `BuildTodoTaskPrompt` to recognise packaging-only feedback and execute the cherry-pick path.
2. Update `BuildWatchdogPrompt` so the watchdog **does** the cherry-pick on detection (already done implicitly via STEP 2C in the current prompt, but worth promoting from "review-loop reset" to "cherry-pick and supersede").
3. Add a reviewer-prompt addendum: when posting CHANGES REQUESTED with packaging-only verdict, include the exact `git` and `gh` commands needed so the next agent has a copy-pasteable script.
