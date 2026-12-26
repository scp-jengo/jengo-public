# TaskManager Projects phase 1 (task 4821, PR #277): the "one group -> old flat tree" fast path skipped the "Other boards" fallback

Review session 2026-10-04, JengoWork board 3. PR #277 merged as 33edfd8 (squash), task moved to `testing` (review_confidence 76, test_confidence 80). Refinement context: [[taskmanager-projects-root-entity-4821-no-project-entity-admin-override-defeats-private-board]].

## Core Claims (each reproduced, not read)
- `ProjectsTree` (AppSidebar.tsx) has two branches: one visible Project and nothing archived renders the legacy flat `BoardTree`; otherwise a header per Project plus an "Other boards" bucket for boards whose Project the user cannot see. The invariant "a board you can open never disappears" was written for the second branch only.
- The server hides a folder when its Project is not visible to a non-admin (`FoldersController.List`), but `GET /api/boards` still returns the board with its `folderId`. A user granted one board inside a folder of a Project they are not a member of sees only the default Project, so they land in the FLAT branch, where `BoardTree` derives root boards as `folderId == null`: the board matches neither the root nor any folder and silently vanishes. Failing vitest first (renders nothing), then fixed.
- Same code, second bug: "Other boards" built display copies with `{...b, folderId: null}`; `renameBoard`/`toggleActive` send `board.folderId` to `PUT /api/boards/{id}`, so renaming such a board moved it out of its folder in a Project the user cannot see. A display-only mutation of a field that handlers also read becomes a silent write.
- Fix (commit 2ae62e6): `BoardTree` treats a board whose folder is not in its `folders` as a root board (`knownFolderIds`), no copies, no mutation. Works for both branches.
- State-enabling check hit: "board accessible, its folder hidden" could not exist before Projects (task 3653 keeps a folder visible whenever it holds an accessible board). Any consumer that assumed `board.folderId` resolves in the folder list is now wrong.

## Verification recipe that worked (old-schema DB for a Program.cs self-heal PR)
1. `git worktree add --detach <path> origin/develop`, build, start the dll by PID with `ConnectionStrings__Default=Data Source=...`, `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS=http://<ip-address>:<port>`. The dev bypass is `GET /api/auth/login` (cookie jar), user is a NON-admin.
2. Seed through the API, kill by PID. **The DB is WAL: copying only the .db gave a 4 KB empty file.** Run `pragma wal_checkpoint(TRUNCATE)` through python sqlite3 first (see [[jengomail-vite-playwright-full-api-mock-plus-wal-sidecar-copy-3009]]), then confirm `Folders` has no new column before booting the PR build on the copy.
3. Restart the PR instance on the same file and count rows: idempotency is proven by 1 project / 1 member / N placements / 1 audit row, not by a unit test on a freshly created DB (the PR's "seeded legacy DB" test is an EnsureCreated DB that already has the column, so it never exercises the ALTER).
4. Playwright: the tree only renders after clicking the active board name in the sidebar header (the inline board switcher, task 4104); the only console errors were `/api/approvals` 403s for the non-admin dev user.

## JengoWork gate detail
Moving to `testing` with scores but no comment from the session returned HTTP 422 `{"gate":"comment","missing":["comment"]}`. Post the single outcome comment first, then PUT status + review_confidence + test_confidence in one call; the PUT echoed all three and a fresh GET confirmed.

## Deferred, for phase 2 (task 4822)
`ProjectBoard.SortOrder` is only written at placement while `Board.SortOrder` drives the sidebar; board delete leaves its `ProjectBoards` row (no FK by design); no member-management UI; default Project is visible to every internal user (ticket text says members only) - all unconfirmed.

## Actionable Takeaways
- When a UI has a "single group -> legacy renderer" fast path, run the multi-group invariants against it explicitly (item whose parent is hidden/unknown) - the legacy renderer usually drops it silently.
- Never null or rewrite a field on a display copy if any handler of that row reads the same field for an API call; make the renderer tolerate the unknown parent instead.
- For startup self-heal changes, prove idempotency and the ALTER ordering on a DB produced by the PREVIOUS build, copied only after a WAL checkpoint.
