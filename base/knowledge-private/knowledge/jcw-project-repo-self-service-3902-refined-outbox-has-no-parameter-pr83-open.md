# JCW task 3902 - project-repo self-service: refinement findings (2026-09-21)

Task 3902 (board 31, jengo-cloud-workspace): admin-UI git chip + "add project repo", and agent self-service
request through the outbox + approval pattern (#1574). Refined to `refined`, value 13, effort 8, intent_confidence 78.

## What the ticket did not say (all verified against the code)

1. **The predecessor is not merged.** The ticket reads "Follow-up of #1586 (PR #83)" as if `POST /admin/api/users/<name>/git-repo`
   and `user.git` were on develop. PR #83 was still OPEN (CLEAN/MERGEABLE) and task 1586 sat in `review`; every git primitive
   exists only on `origin/task/1586-git-server-knowledge-repo`. Check: `git branch -r --contains <sha>` and
   `git merge-base --is-ancestor <sha> origin/develop`. Written into the spec as a HARD PREDECESSOR (still `refined`, not `needs input`).
2. **The outbox pattern has no parameter.** `portal/lib/service-actions.js#findOutboxRequests` accepts a file only when its
   name minus `.request` is a whitelisted action type; the runner dedups on user+actionType; the status sidecar is one per
   actionType. A `create-git-repo` action needs the project as a dimension (filename `create-git-repo.<project>.request`,
   registry entry `project`, sidecar per project). validateProject() (`^[a-z0-9][a-z0-9-]{0,39}$`, `knowledge` reserved) makes the
   name filename-safe by construction, but the runner must re-validate.
3. **"Runner with the admin token" collides with the token boundary.** `docs/git-server.md` says the Gitea admin token
   never leaves the provisioner process, and the provisioner is the single writer of `tenants.json`. The runner is a separate
   SYSTEM schtask, so the clean design is: runner -> `POST <ip-address>:7689/admin/api/users/<name>/git-repo` with `x-prov-secret`,
   not importing `provisionGitWorkspace` (which lives inside provisioner.js, a server with side effects).
4. **admin.html `showRetry` requires `u.email`**, but `integrations-retry` runs the git step without one - a git-only failure on a
   user with no e-mail would show a chip but no retry button.

## Tool traps hit this session

- Write tool cannot create files at the `C:\` root (`EPERM ... mkdir 'C:\'`); use the working directory for payload files.
- The 2485-char description cap needed four trim passes on a spec with 7 Done-when items; measure with python `len()` on the
  decoded string before the PUT, not by eye.
- Refinement auto-advance did NOT fire again (description+name+value+effort with intent_confidence already set): PUT response
  still `backlog`; the explicit `{"status":"refined"}` PUT succeeded first try. Confirms
  `jengowork-refined-auto-advance-blocked-by-extra-score-field-3054.md`.
- `git remote -v` can print a token embedded in an origin URL. Mask it when displaying (`sed -E 's#//[^@]*@#//***@#'`) and never echo it; prefer SSH or a credential helper so no token sits in the remote URL.

## Connections

- `docs/service-actions.md` (the #1574 pattern), `docs/git-server.md` section 7 (names #3899-#3902 as the follow-ups).
- Siblings: 3899 (deploy Gitea, blocks live E2E), 3900 (nodes), 3901 (core wrap-up push).
- `jengo-cloud-workspace-3626-e2e-core-basis-both-engines-live.md` (same repo, same board).
