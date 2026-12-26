# jengo-live-meeting: the "one-off red" in folders-api tests is a deterministic port-3981 clash, not a flake (task 3549)

Task 3549 (semantic Ask search), PR <github-org>/jengo-live-meeting#50, review bounce "conflicts with develop". Merged develop into the branch on 2026-09-25 (no rebase).

## What was wrong with the earlier diagnosis

The 3554 review note (`jengo-live-meeting-calendar-prefs-3554-...`) saw 3 failures in `test/folders-api.test.js` on a full `node --test` run, saw them pass on re-run, and filed it under "one-off red on this shared host". That was the wrong model. It is deterministic given parallel execution:

- `test/folders-api.test.js` has `const PORT = 3981`.
- `test/calendar-endpoints.test.js` has `startServer(3981)`.
- Both files are on `develop` (from PR #52 and PR #51 respectively). `node --test` runs files in parallel, so whichever server binds second talks to the other file's app: folders routes answer 404 (`404 !== 200`, "every route is a 404").

Proof used, in one minute: `node --test --test-force-exit test/calendar-endpoints.test.js test/folders-api.test.js` = 15 pass / 3 fail, twice, identical. Each file alone = green. Full suite with `--test-concurrency=1` = only `iam-only.test.js` (the known Windows libuv teardown crash) fails.

develop's GitHub CI stays green because the runner's timing/concurrency never overlaps the two files, so the defect is invisible there and looks like "my merge broke folders" on a fast local run. Filed as task 4294 (make both ask the OS for a free port, as `agent-access.test.js` already does after the 4000 review).

## Rules of thumb

1. A red test that passes alone and fails in the full run is a shared-resource clash until proven otherwise. `grep -n '<port>' test/*.js` for the port in the failing file before calling it flaky or blaming the merge.
2. To keep a merge review honest on a host with this clash, run the full suite with `--test-concurrency=1` and quote that count, plus the two-file repro so the reviewer sees the cause.
3. Do not fix an unrelated develop test file inside a feature PR that is only being un-conflicted; file it (4294) and say so in the PR body.

## Same round, third occurrence of the SCHEMA_VERSION twin bump

PR #50 also set `SCHEMA_VERSION = 6` (for `transcript_segment.embedding_model`) while develop had already gone 5 -> 6 (folders) -> 7 (calendar prefs). Resolution again: next free number (8), keep every earlier version in the comment. The number is only a label because `migrate()` self-heals columns (PRAGMA table_info check), so the choice cannot corrupt a database. Expect this on every feature PR that touches the schema and sits open while siblings merge; see the 3554 note.

## Small host facts hit this round

- `playwright.config.js` no longer dies with EPERM on Windows after develop PR #62 (task 4038): `npx playwright test` ran 33/33 locally on the merged tree in ~37 s. Earlier PR bodies saying "cannot run Playwright here" are stale once develop is merged in.
- From Python on this host, `subprocess.run(['bash', ...])` resolves to the WSL launcher ("Windows Subsystem for Linux has no installed distributions"). Fetch text with a shell redirect to a task-stamped file and let Python read the file instead. (Related: `windows-python-cp1252-unicode-trap.md` - printing an emoji from the PR body also died on cp1252.)
- Ambient `GH_TOKEN` is the <ambient-account> account, which cannot see <ci-account> repos. A tiny wrapper that loads the <ci-account> token into `GH_TOKEN` for a single `gh` call works; git push over the `github.com-<github-org>` SSH alias needed nothing extra. `gh api -X PATCH .../pulls/N --input file.json` updated the PR body.

Related: `jengo-live-meeting-calendar-prefs-3554-review-allowlisted-feed-carries-excluded-field-and-twin-schema-version-bump.md`, `jengo-live-meeting-windows-host-test-harness-quirks-and-fake-upstream-preload-3554.md`, `jengo-live-meeting-4014-merge-taking-develop-side-drops-branch-env-wiring-and-fast-test-poller-flake.md`.
