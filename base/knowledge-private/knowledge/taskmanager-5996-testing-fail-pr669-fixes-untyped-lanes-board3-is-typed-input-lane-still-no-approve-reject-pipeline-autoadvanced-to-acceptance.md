---
title: TaskManager 5996 testing lane - FAIL: merged PR #669 only fixes untyped lanes, board 3 is fully typed, input lanes still have no Approve/Reject; pipeline had already auto-advanced the task to acceptance on a pre-set test_confidence
source: JengoWork task 5996 (board 3), TESTING dispatch 2026-10-21 (agent-b4f91a); change = <github-org>/taskmanager PR #669, merge f0fa1a98, live v869 / 935e21cf
type: pattern
date_integrated: 2026-10-21
tags: [taskmanager, testing-lane, lane-aware-header, typed-vs-untyped-lanes, scratch-instance, auto-advance, test-confidence]
relevance_to_jengo: A merged fix can be a no-op on the live board because it is keyed on a data shape (untyped lanes) the live board no longer has; a tester has to check the live data shape, not just the diff, and has to know that a pre-set test_confidence can let the pipeline skip the tester entirely.
---

# Result

Backend build clean, frontend `tsc -b` + vite build clean, LaneAwareTaskHeader tests 13/13, full frontend suite 1285 pass / 91 fail with the identical 91 red on the commit before the merge (1a572ae0), so nothing new. Real Chromium on a scratch instance of the live build: approval lanes show "Approve" + "Not OK"; input lanes (the task's own example, `execute input`) show only a text box and "Submit response". test_confidence set 30 (was 82), one evidence comment through `invoke_action execute` (acceptance -> execute backlog, comment gate satisfied in-call).

# The finding: a fix keyed on a data shape the live board no longer has

PR #669 made `LaneAwareTaskHeader` detect UNTYPED lanes (`laneType` empty) through `humanLaneKindOf` (executionMode waiting = input, canonical approval names = approval). That is the shape of every lane on a freshly created board (the default template still has no lane types: `prioritization input` exec=waiting, `quotation approval`, `accept obsolete`) and of old boards. Live board 3, where the owner's screen is, was migrated: `GET /api/boards/3/swimlanes` shows `laneType` human-input / human-approval on every human lane (`execute input` = human-input, `execute approval` = human-approval). So the typed branches run, and #669 changes nothing there. And the typed human-input branch never had Approve/Reject at all: textarea + Submit only, which is exactly "I have to type approve by hand".

Cheap check before trusting any lane-UI fix: read the live board's lanes (`/api/boards/<id>/swimlanes`, fields `laneType`, `executionMode`, `defaultTransitions`) and see which branch of the code the live data takes.

# Why the task reached acceptance before the tester finished

The activity log showed `review backlog -> review ready -> testing backlog` (Ready-lane auto-advance, 20:22), then `testing backlog -> testing ready` (20:31), `deploy backlog -> deployed` ("deploy confirmed: running 869, needs >= 850", 20:31), and the task read `acceptance` when I re-fetched. `test_confidence` was already 82 and had been written at 19:21 together with review_confidence by another session that ran no browser test. With intent 80 / implementation 80 / review 85 / test 82 all >= 80 the confidence auto-advance walked the task through the testing lanes while the testing agent was still running. Consequence for a tester: re-fetch the task before posting the verdict (do not trust the status read at the start), overwrite test_confidence with the honest value ("82% -> 30%" in the comment), and if the verdict is FAIL step back from acceptance with `invoke_action execute` (target lane 37, comment inside the call; board 3 has no `todo` status). The same route was used for 5953.

# Tester recipe notes (all reusable)

- The vault `taskmanager` key is an agent user, and `LaneAwareTaskHeader` returns null when `me.isAgent`, so the live UI cannot show this header to an agent key. Use a scratch instance with the Development dev user (`GET /api/auth/login` sets the cookie; userId 1 `the owner`, human, not admin).
- Scratch recipe that worked in about 20 min: `git worktree add --detach C:\projects\test-<id> <live sha>`; `npm ci` in `frontend` (about 2 min); `dotnet build TaskManager.Api` (about 50 s); `npm run build` writes `TaskManager.Api/wwwroot`; start the dll with PowerShell `Start-Process` and `$env:ConnectionStrings__Default='Data Source=C:/temp/<x>.db'` (a bash `"A=B C" cmd` prefix with a space is NOT a valid env assignment: it fails with "No such file or directory"); restart once after the frontend build so wwwroot is served. Stop only the recorded PID after checking its command line names the dll.
- `POST /api/boards {"name":..}` makes a board from the default (untyped) template. To emulate a typed board like board 3, set `Swimlanes.LaneType` per lane with sqlite3 while the API runs; `GET /api/boards/<id>/swimlanes` reflects it immediately.
- `POST /api/items` into a non-backlog lane needs `value`, `effort`, `urgency`, `intentConfidence` in the body or it answers 422 `gate: scores`. Numeric `/board/<boardId>/task/<taskId>` URLs open the detail panel.
- `GET /api/tasks/<id>` returns `task.swimlaneName` and `transitions` (the lane's `defaultTransitions` in order); the header's Approve takes `transitions[0]`, Reject `transitions.at(-1)`, and silently does nothing when the list is empty (no request, no message) - reproduced by setting `DefaultTransitionsJson='[]'` on the lane.
- Baseline-compare a red full suite with `vitest run --reporter=json --outputFile=...` on both commits (second worktree with a `mklink /J` junction to the first one's `node_modules`; remove the junction with `rmdir` BEFORE `git worktree remove`) and diff the failing test names.

# Open for the owner (named in the task comment)

Should Approve/Reject appear on every input lane or only on decision-type questions, and what should Reject do on an input lane? Draft PR #571 (buttons on input lanes) is the existing attempt; PR #550 (destination by lane role) and draft PR #599 (visible green/red buttons) overlap. From board 3's transition lists (not clicked there): `execute approval` Approve goes to execute backlog and Reject to execute ready, and `accept obsolete` has a single target so both buttons go to obsolete.

# Connections

[[taskmanager-5993-review-round2-pr684-merged-develop-moved-again-keep-ours-diff-proof-testing-backlog]] (same tester lane, held for a different reason), [[taskmanager-5812-wf9-testing-lane-pass-on-scratch-live-lacks-merge-deploy-check-passed-on-stale-merged-version-691-vs-707]] (scratch-instance recipe origin), [[taskmanager-4687-testing-lane-four-eyes-agent-key-cannot-prove-two-person-flow-live-local-instance-of-deployed-sha-sqlite-seed]] (agent key cannot stand in for a human).
