---
title: TaskManager review - live verification recipe (scratch instance, dev login, Playwright) and the three-merges-in-one-review race
source: JengoWork task 4773 review of PR #254 (<github-org>/taskmanager), 2026-10-02
type: pattern
date_integrated: 2026-10-02
tags: [taskmanager, review, live-verification, playwright, scratch-db, vault, concurrent-develop]
relevance_to_jengo: A reviewer of a TaskManager API/UI change can do a real HTTP + browser round trip in about ten minutes with no credentials and no shared state; the recipe and its three traps are not written down anywhere else.
---

# TaskManager: live verification during review, without touching anything shared

Reviewing PR #254 (reject create into Done/Obsolete) the gate tests were green, but a review needs a falsifiable
live check: a real HTTP round trip plus a real browser. This is the recipe that worked, and what bit me.

## Recipe
1. **Review worktree off the PR head, merge develop into it** (`git worktree add -b review/<id> <path> origin/<pr-branch>`,
   then `git merge origin/develop`). Never touch the base checkout (it is on `main` with untracked files).
2. **Scratch API instance, specific PID**: build, then start the DLL directly (not `dotnet run`, which forks a child
   and hides the real PID):
   `ASPNETCORE_ENVIRONMENT=Development`, `ConnectionStrings__Default=Data Source=C:/temp/<id>/scratch.db`,
   `ASPNETCORE_URLS=http://<ip-address>:<free port>` (5230 and many 5xxx ports are taken on the dev server; check
   `netstat -ano`). Launch with PowerShell `Start-Process -PassThru`, write `$p.Id` to a file, kill only that PID at the end.
3. **No auth setup needed**: in Development, `GET /api/auth/login` signs in the configured `Auth:DevUser` (a human,
   admin) and sets the cookie. `curl -c jar -b jar` is enough; `POST /api/boards {"name":..}` seeds the default
   canonical lane set. Lane rename for a "custom board" case is `PUT /api/boards/{boardId}/swimlanes/{laneId}`
   (not `/api/swimlanes/{id}`, which 405s).
4. **Inspect the scratch DB read-only** with Python `sqlite3` (`file:...?mode=ro`, uri=True) to confirm side effects
   (e.g. TransitionViolations rows) instead of trusting the API's own answer.
5. **UI**: `cd frontend && npm ci && npm run build` writes into `TaskManager.Api/wwwroot`; rebuild the API AFTER that
   (static-web-assets manifest, see [[taskmanager-local-verification-stale-bin-after-stash-and-wwwroot-build-breaks-factory-tests-4773]]),
   do not run `dotnet test` afterwards without wiping bin/obj. Python Playwright works with
   `PLAYWRIGHT_BROWSERS_PATH=C:/ms-playwright` (the per-user cache is empty). Board URL is `/board/<publicId>`.
   **Empty lanes render collapsed**: click `.lane-collapsed-open` (filter by `.lane-collapsed-name` text) first, then
   `.lane-add-btn`, fill `.add-card-form textarea`, click `.add-card-form .btn.primary`.
6. Count requests by side effect (violation rows 5 -> 6), not by browser console noise: one submit showed three
   "403" console lines, but only one create reached the server.

## Traps hit
- **`vault-api.py credential <proj> <id>` prints `[*] Fetching...` / `[+] Credential Details:` before the JSON.**
  `json.loads(stdout)` fails and a naive fallback exports the whole 1 KB blob as `GH_TOKEN` ("Bad credentials").
  Parse from the first `{`: `t[t.index('{'):]`, then `['password']` (the CI account PAT, from the vault).
  The ambient `GH_TOKEN` is <ambient-account> and cannot see `<github-org>/taskmanager`; the gh keyring tokens are all dead.
- **Develop moved three times during one review** (#258, #251, #257 merged while I verified). Each time the PR's
  GitHub state flipped to diverged/UNKNOWN and AGENT_PROGRESS.md conflicted (two sides appended at EOF, diff3 shows an
  EMPTY base block). Resolve mechanically: keep the base block + develop's entries + the PR's entry last; verify
  `git diff origin/develop -- AGENT_PROGRESS.md | grep -c '^-[^-]'` is 0 and the seams keep each Done/Verified/Left
  trio contiguous. When the new develop commit touches the same file the PR edits (here `BoardView.tsx`), a clean
  textual merge is not enough: re-run tsc + the file's tests + the new commit's tests before pushing. Re-check
  `gh pr view` state and `origin/develop` immediately before `gh pr merge`.
- Rebuild a single clean merge commit (reset to the PR head, merge once, `git diff <tested-branch> HEAD` empty) so the
  pushed history has a meaningful message and the Jengo trailers, instead of pushing a branch named `review/...`.

## Connections
[[taskmanager-create-into-done-gate-4773-refined-agents-already-blocked-importer-controllers]] (the refinement of this task),
[[ci-account-github-token-in-vault]] (gh auth for <ci-account>), [[seo-god-github-cli-all-accounts-revoked-746]] (keyring tokens dead host-wide), [[live-concurrent-worktree-detection-via-repeated-diff-growth]].
