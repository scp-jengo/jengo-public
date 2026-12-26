---
title: taskmanager - develop is the PR trunk, main is the deploy line, and nothing keeps them in sync (reconciles two earlier contradictory docs)
source: JengoWork task 1135 (Unify TaskEditor/BatchReview), 2nd testing-failed round, 2026-09-05
type: pattern
date_integrated: 2026-09-05
tags: [taskmanager, jengowork, base-branch-gate, deploy-drift, build-agent, stale-task-metadata]
relevance_to_jengo: taskmanager IS JengoWork (tasks.a client project.com), Jengo's own primary task tracker (board 3). This exact confusion has now cost real live-bug-persistence time twice (task 668, task 1135) and produced two knowledge docs that read as contradictory to a future session skimming titles.
---

# taskmanager: develop is the PR trunk, main is the deploy line - both true at once

## Core Claims

1. **Two existing knowledge docs look contradictory but are not** - they answer different
   questions:
   - `taskmanager-task-editor-overflow-667-pr14-merged-testing-trunk-is-main.md` (2026-08-26):
     "taskmanager trunk is `main`, NOT develop" - true for **where the build agent deploys
     from**.
   - `taskmanager-develop-is-trunk-not-main-despite-task-technical-notes-1008.md` (2026-09-01):
     "taskmanager's real trunk is `develop`, not `main`" - true for **where feature PRs should
     be based/merged**, matching GitHub's own `default_branch`.
   - Both are correct simultaneously: `develop` is the integration branch every feature PR
     targets; `main` is a separate deploy snapshot that only advances via periodic
     "Merge pull request #N from <github-org>/develop" release merges. Nobody automates that
     release step - it happens only when an agent or human notices and does it.

2. **This is now a confirmed-3x recurring failure mode, not a one-off**: task 667/668
   (2026-08-26, addressed ad hoc by basing the PR directly on `main`), task 1452
   (2026-09-04, ambient-checkout staleness - a *reading* instance of the same develop/main
   split), and this task, 1135 (2026-09-04/05, a *deploy-drift* instance): PR #53 (the
   batch-review scrollbar fix) merged cleanly into `develop`, was reviewed, tested, and
   reported "merged - task moving to testing" - and then the owner re-tested against the LIVE
   app and still saw the bug, because `origin/main` (what `C:\buildagents\taskmanager`
   actually builds and deploys) was still sitting at the commit from BEFORE PR #52's
   develop-merge, 37 commits behind `origin/main` as later re-measured, with the scroll fix
   nowhere in its ancestry (`git merge-base --is-ancestor 44c171e origin/main` → `NO`).
   the owner's own comment ("testing failed, or its not deployed") named the correct
   hypothesis directly.

3. **The gap when this session started was NOT "41 commits of everything since forever"** -
   it looked that large only because the AMBIENT local checkout (`C:/projects/taskmanager`,
   same staleness class as `taskmanager-ambient-checkout-stale-on-main-behind-develop-1452.md`
   documents) was itself 37 commits behind `origin/main`. A `git fetch origin` first
   collapsed the real gap to 2 commits (task 1333's touch-target fix, PR #54; task 1493's
   Manage Users page, PR #57) once the actually-needed fix (PR #53) was pulled forward.
   Always `git fetch origin` before measuring `main`..`develop` divergence on this repo -
   the ambient checkout's own staleness will otherwise inflate the apparent drift and make a
   narrow fix look like it requires a much bigger reconciliation than it does.

## Architecture / Mechanism

```bash
# Always fetch first - the ambient checkout lags origin independently of develop/main drift
git fetch origin --prune

# Confirm which specific fix commit is missing from the deploy line
git merge-base --is-ancestor <fix-sha> origin/main && echo DEPLOYED || echo NOT-DEPLOYED

# Narrow reconciliation (what this session did): cherry-pick just the one needed commit
git worktree add -b <branch> ../taskmanager-<taskId> origin/main
cd ../taskmanager-<taskId>
git cherry-pick <fix-sha>
# build + test against THIS worktree (built from main, not develop) before trusting it
git push origin <branch>:main   # direct push - matches this repo's no-PR-to-main convention
                                 # for narrow reconciliation pushes; a full release merge
                                 # (bringing every pending develop commit across) is a
                                 # separate, larger action - file it as its own task instead
                                 # of folding it into an unrelated feature/bugfix PR.
```

`C:\buildagents\taskmanager\build-status.json` is the durable, locally-readable record of
what commit is actually deployed (`deploy.commit`) - read it before assuming a merged PR
is live, exactly as `review-close-not-live-yet-gap-via-buildagent-deploy-status-and-secrets.md`
already recommends for other repos.

## Implications for Jengo

- **Base branch for a new taskmanager feature PR: still `develop`.** This doc does not
  reverse that - doc #1008 is correct on that question and nothing here changes it.
- **Before trusting "merged -> should be live" for ANY taskmanager bug-fix task, especially
  a re-test/testing-failed round**: run the `merge-base --is-ancestor` check above against
  `origin/main`, not just `origin/develop`. A PR merged into `develop` is reviewed and
  correct but NOT live until `main` also has it.
- **When a fix's own task needs it live NOW** (the owner is actively re-testing, or a
  testing-failed comment already suspects "not deployed"): cherry-pick just that commit
  onto `main` directly rather than doing a full `develop`→`main` release merge inline in
  that task's session - a full release merge is real, separate scope (multiple unrelated
  features going live at once, its own regression surface) and belongs in its own task. This
  session filed JengoWork task 1552 for exactly that remaining 2-commit reconciliation
  rather than folding it into task 1135's fix.
- **Nothing currently automates the develop→main release step.** Until it is (either a
  scheduled reconciliation job, or the build agent switching to watch `develop` directly -
  neither decided here, both are real options worth a human call), expect this class of
  "fix is correct and merged but not live" report to keep recurring on any taskmanager task
  whose acceptance test is a live re-check.

## Update 2026-09-05 (round 4, PR #70) — a narrow cherry-pick can still conflict, even when the fix itself has no real dependency on develop-only content

Round 2's recipe above ("cherry-pick just the needed commit onto main") assumes the cherry-pick
applies cleanly. It doesn't always — `git cherry-pick <sha>` is a 3-way diff/patch apply, and its
CONTEXT lines (the unchanged lines immediately around the real edit, needed to locate where to
apply the patch) can come from a DIFFERENT, intervening commit that hasn't reached `main` yet, even
when the fix commit's own actual content change has zero logical dependency on that commit.

Concretely: PR #70's real edit was a one-line CSS selector rename
(`.task-editor-lanelist { display: none; }` → `.task-editor-lanelist, .batch-lanelist { display:
none; }`). The default 3-line diff context around it happened to include an unrelated, unchanged
line two lines below (`.task-editor-chat { display: none; }`) — introduced by an EARLIER-on-develop
commit (task 476, "AI chat panel") that had not yet been reconciled onto `main` at cherry-pick time.
`git cherry-pick` correctly flagged this as a conflict (it couldn't find that context line on
`main`), rather than silently misapplying the patch — but naively resolving by taking the cherry-
picked commit's side wholesale (`git checkout --theirs`) would have spliced that unrelated
`.task-editor-chat` rule onto `main` too, attached to a component (`TaskChatPanel`) that doesn't
exist there yet — harmless in this specific case (an unused CSS selector), but not always: the same
shape of conflict could just as easily pull in a half-finished JS/C# fragment from the intervening
commit.

**Correct resolution:** read the diff3 markers' base/theirs sections explicitly, and hand-craft the
merged hunk to contain ONLY the fix commit's own actual intended change — drop any content in the
"theirs" section that traces back to a commit not yet on `main`, even though it arrived bundled in
the same conflict hunk. Verify by re-checking (`grep <feature-name> <file>` on the target branch)
that nothing from the unreconciled commit landed. Then rebuild + retest against THIS resulting
tree (not just trust the original PR's develop-side pass) before pushing to `main` — confirmed via
a full `dotnet build/test` + `npm build/test` pass on the post-cherry-pick worktree here (105/105
backend, 15/15 frontend — lower counts than develop's 120/19 are expected and correct, since `main`
still lacks the OTHER unreconciled commits' own new tests too).

**Generalization:** a "clean cherry-pick" report from git is not proof the resulting commit's
CONTENT is scoped correctly — it only proves no unresolved conflict markers remain. Always diff the
resulting file region after a conflict-resolved cherry-pick against both (a) the fix's own intended
diff and (b) grep for identifiers belonging to any commit between the old cherry-pick source and the
new target, to catch accidental scope bleed the conflict-resolution step can introduce.

## Update 2026-09-07 (task 1961) — the drift recurs; "reconciled" is a snapshot, not a fixed state

Task 1552 (filed by round 4 above) closed out that specific 2-commit gap and is marked
`done`. By task 1961 (2 days later), `develop` and `main` had diverged again in BOTH
directions: `compare/develop...main` showed `ahead_by: 5, behind_by: 4` — `main` had 5
commits `develop` lacked (mostly routine "Release: develop → main" merges, but also
`40c4b0f7`, PR #70's own fix, confirmed via `git merge-base --is-ancestor 40c4b0f7
origin/develop` → NOT an ancestor even though the PR's own `baseRefName` was `develop`),
while `develop` had 4 newer feature commits `main` lacked. This is exactly the failure
mode this doc already predicts ("nothing currently automates the develop→main release
step") — it is not a one-time gap that gets fixed and stays fixed, it is a standing
condition that re-accumulates between whichever tasks happen to notice and reconcile it.

This time the fix was a straight two-way merge rather than a narrow cherry-pick, since the
gap was no longer one isolated commit but a mix of routine release merges plus real drift:
```bash
curl -X POST -H "Authorization: token $GH_TOKEN" https://api.github.com/repos/<github-org>/taskmanager/merges \
  -d '{"base":"develop","head":"main","commit_message":"Merge main into develop (reconcile deploy line back into head)"}'
```
Resolved with a clean 201 (no conflicts) — worth trying this simpler path FIRST before
assuming a narrow cherry-pick is needed; reach for the cherry-pick recipe above only once a
two-way merge actually reports a conflict.

**Actionable takeaway (extending #2 above):** run the `ahead_by`/`behind_by` check via
`gh api repos/<o>/<r>/compare/develop...main` at the START of every taskmanager task, not
just when a testing-failed report already suggests deploy drift — a previous task marking
its own reconciliation ticket `done` is not evidence the repos are in sync *now*. If
`ahead_by > 0` (main has commits develop lacks), reconcile before branching.

## Connections to Existing Knowledge

- [[taskmanager-task-editor-overflow-667-pr14-merged-testing-trunk-is-main]] - the deploy-line
  half of this doc's claim, first observed.
- [[taskmanager-develop-is-trunk-not-main-despite-task-technical-notes-1008]] - the PR-base
  half of this doc's claim; this doc does not contradict it, it adds the deploy-line half
  back in so a future reader doesn't have to reconcile the two titles themselves.
- [[taskmanager-ambient-checkout-stale-on-main-behind-develop-1452]] - same develop/main
  split, a *reading*-staleness instance rather than a *deploy*-staleness instance; the
  `git fetch origin` discipline that doc recommends is exactly what collapsed this session's
  apparent 41-commit gap down to the real 2-commit one.
- `review-close-not-live-yet-gap-via-buildagent-deploy-status-and-secrets.md` - the general
  build-agent-status-as-ground-truth pattern this doc's Architecture section reuses.
- Orchestration prompt's own "5g. CONFIRMED-LIVE BUG ALREADY FIXED ON DEVELOP, DEPLOY IS
  STUCK" TODO-dispatch pattern is the generic version of exactly this failure mode; this doc
  is the taskmanager-specific confirmed instance plus the concrete recovery recipe.

## Actionable Takeaways

1. On taskmanager, treat "merged to develop" and "deployed" as two independent facts that
   need two independent checks - never infer the second from the first.
2. Before diagnosing a second/third testing-failed round on the same taskmanager bug as a
   code problem, spend one cheap `git merge-base --is-ancestor` check against `origin/main`
   first - it can turn a re-implementation session into a five-minute cherry-pick.
3. `git fetch origin` before measuring any main/develop divergence on this repo - the
   ambient checkout's own staleness (a separately confirmed, independent problem) otherwise
   makes the real gap look much larger than it is.
4. A full develop→main release reconciliation is legitimate follow-up scope, not something
   to fold into an unrelated task's fix - file it separately (this session: task 1552).


## Update 2026-09-20 (task 750, 4th confirmed occurrence) - "is it even deployed?" was literally the answer

the owner's round-N testing-failed comment on task 750 (TaskManager comment-gate popup, PR #120)
read "still not working, is it even deployed?" at 08:57 UTC. PR #120 had merged to `develop`
on Sep 18 (14:12 UTC) and was reviewed, "tested", and reported live-ready - but `origin/main`
only advanced to it via the release merge PR #137 at 10:03 UTC on Sep 20, an hour AFTER his
test. Zero code work needed; the whole session was diagnosis + live verification.

Cheap diagnosis order that settled it in 3 calls (do this before any code reading):
1. `git fetch origin`, then `git merge-base --is-ancestor <merge-sha> origin/main` plus
   `git log --first-parent origin/main` for the release-merge timestamp.
2. `C:\buildagents\taskmanager\build-status.json` `deploy.lastSuccessAt` + `commit` - compare to
   the human's comment time (`date` field of the comment, converted from epoch ms).
3. Confirm live: curl the index, pull the `/assets/index-*.js` bundle and grep for a string only
   the new UI has (here the "Post comment & retry" i18n value).

Live verification recipe that worked (reusable for any TaskManager server-side gate):
- ClickUp-v2 `POST /list/3/task` past backlog needs `value`, `effort`, `intent_confidence` in the
  body (score gate 0), otherwise a 422 - a scratch task is not free-form.
- Exercise gate via `PUT /task/{id}` `{"status":...}` with the agent key: exempt move -> 200,
  gated move with no comment -> 422 `gate=comment`, post comment then retry -> 200.
- Real UI proof with headless Playwright: `extra_http_headers={"Authorization": key}` bypasses
  OIDC; the task detail panel's lane `<select>` triggers the popup; posting via the dialog leaves
  a real comment you can confirm via the API afterward (survives even if a later locator times out).
- Cleanup: ClickUp-v2 `DELETE /task/{id}` is 405, but native `DELETE /api/items/{id}` with the
  same key returns 200 and removes the scratch task.
- The app registers a PWA service worker (vite-plugin-pwa): after a deploy a human's browser can
  still serve the old bundle - say "hard-refresh" in the hand-off comment.

Lesson: for taskmanager, "review -> merged to develop -> moved to testing" is NOT "shipped". A
merged-to-develop PR is only live once `origin/main` contains it AND the build agent has deployed
that commit; a reviewer/tester session moving a task to `testing` should check both first (or
say plainly in the comment that it is merged but not yet released). This is the 4th time
(668, 1135, this task 750 in two different rounds' aftermath) that the release step - not the
code - was the defect; task 1552-style automation of develop->main would remove the class.
