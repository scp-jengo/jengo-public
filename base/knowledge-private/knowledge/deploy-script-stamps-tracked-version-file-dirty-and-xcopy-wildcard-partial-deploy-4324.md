# Deploy script that stamps a tracked VERSION file: `-dirty` forever, and xcopy wildcard partial deploys (task 4324)

Context: review of debate-thermometer PR #21 (`deploy/deploy.cmd` + `version.py`, the fix for the
JengoAGI `version-tracking-check` gap task "Add deploy-time version tracking to ..."). The first
commit looked finished and its own build was clean; three defects only showed up by actually
running the script and the whole test suite.

## 1. A deploy script must not rewrite a TRACKED version file in the repo

`deploy.cmd` ran `git describe --tags --always --dirty`, then wrote the result into the repo's own
committed `VERSION`. That edit dirties the working tree, so the NEXT deploy always stamps
`<rev>-dirty` (reproduced: `79da398`, then `79da398-dirty` with nothing else changed). It also
leaves the checkout permanently modified for `git pull`.

Pattern that works: keep the tracked `VERSION` as a fixed baseline (JengoAGI's
`VersionTrackingService.TryVersionFile` only needs a non-empty `VERSION`/`version.txt` in the repo),
write the real stamp into the DEPLOY directory only, and do it as the LAST step. On any failure delete
the stamp so the app reports `unknown` instead of a version it does not contain.

## 2. `xcopy /E` with a wildcard source recurses

`xcopy /E /Y /I "%REPO%\*.py" "%DEST%\"` is not "top-level .py files": with `/E` it also walks the
subdirectories, copies `tests\*.py` (tests ship to production) and creates EMPTY directories for
subfolders without a match (`neutrality\` arrived without `testset.json`; `/methodologie` calls
`neutrality.load_testset()` and raised FileNotFoundError on the deployed copy). Drop `/E` on the
wildcard line, copy data directories explicitly, and put `|| goto :fail` after every xcopy; without
it the script prints "done" after a failed copy, which is the exact "partial deploy goes unnoticed"
incident the version stamp was meant to expose.

## 3. Two small cmd facts

- `echo %V%> file` treats a SINGLE-digit `%V%` as a handle (`echo 7> f` writes nothing, prints
  "ECHO is off."). Longer all-digit values are fine. `> "file" echo %V%` has no such trap.
- Let the script read `DEPLOY_DIR` from the environment (`if not defined DEPLOY_DIR set ...`). A
  hard-coded `C:\deployed\...` makes the script untestable and dangerous to run in a review; I had to
  copy it with the path swapped to rehearse it. With the override, a unittest can run the real
  script into a temp dir (skip unless `os.name == "nt"`) and assert: runtime files present, `tests\`
  absent, repo `VERSION` bytes unchanged, a second run stamps the same value, a failing copy removes
  the stamp. Two mutations (drop the neutrality copy; put `/E` back) were caught by those tests.

## 4. Do not overwrite an API contract field with the build id

`GET /api/v1/` had `"version": "v1"` (the API version clients pin on, asserted by an existing test).
The PR replaced it with the build id and broke `test_discovery_and_docs_need_no_key`, which passes on
master. Add a separate `build` field. Rule of thumb for any "add version tracking" ticket: grep for
existing `version` fields and tests first.

## 5. JengoWork gate `completion_evidence`

Moving a task to `testing` after merging the PR returned HTTP 200 with
`{"gate":"completion_evidence","missing":["merged_pr"]}` (no `err` key, no status change; the
review_confidence in the same PUT was not stored either). The task needs a linked PR: MCP
`add_github_reference(task_id, pr_url)` (the project has no auto-detected repo, `configured:false`),
then repeat the status PUT ONCE; it landed (`status: testing`, `review_confidence: 78`). Read the body
of every status PUT.

## Cross-links

- A review that finds small mechanical defects in the PR's own files can fix and merge in-session (same
  precedent as debate-thermometer PR #12); here the repo is trunk-only (`master`, no `develop`).
- `knowledge/jengowork-testing-status-server-blocked-review-is-ceiling.md` for the other status gate.
