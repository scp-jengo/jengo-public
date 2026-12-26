# Testing the remote test-runner (task 5960): how to exercise it without side effects, and the score PUT that moves the card

Task 5960 (remote test-runner on the dev server, PR #666 merge 28aeaa3) was tested 2026-10-21 by the independent testing lane. PASS, test_confidence 80, card ended in `acceptance`.

## How to test the runner cheaply and safely
- Client: `python scripts/remote-test/remote_test.py submit --ref <sha> --suites mcp --task <id>` from a throwaway detached worktree of origin/develop. It pushes an annotated tag `remote-test/<task>-<stamp>-<sha7>`; the service (scheduled task `Jengo-RemoteTestRunner`, health `http://<ip-address>:5340/health`, `/status`) picks it up within ~30 s, runs requests strictly FIFO and one at a time, comments `[REMOTE TEST] ...` on the task and deletes the tag.
- Use `--suites mcp` (about 10 s) to prove the whole path (tag, queue, run, comment, tag cleanup) without holding the shared queue for 25-60 min (a full backend run alone is 25-50 min).
- Use `--ref <an ancestor of develop>` (for example the merge commit of the PR under test), NOT develop's tip. `save_baseline` runs for any run whose sha equals develop's tip and merges the suites that ran into the stored baseline while overwriting its `sha`/`savedUtc`, so a partial run of the tip would re-label the backend/frontend red sets as coming from the tip.
- Serial-queue proof: submit while someone else's run is `current`; `runner.log` shows the other run `finished` and yours `starting` in the same second, and `Get-CimInstance Win32_Process` shows one `dotnet test` under `C:\buildagents\remote-test-runner\repos`.
- Client guard: a local, unpushed commit is refused with "run git push first", exit 2. Make that probe with `git commit --allow-empty` in the throwaway worktree, then `git reset --hard` back.
- Do not stop the live service to test the watchdog while other agents have runs queued; the unit tests (`scripts/test_remote_test_runner.py`, 44) cover registration and single-instance, and the watchdog restart path is the generic `schtasks /end` + `/run` used for every service.

## Board behavior learned
- `PUT /task/{id}` (or `update_task`) with `test_confidence` while the other three scores are already >= 80 moves a card from `testing backlog` to `acceptance` BY ITSELF; the PUT response body already shows `"status":"acceptance"`. There is no separate status move to make, and the evidence comment can be posted after the score (the order the prompt asks for: score first, then comment). Read `status` off that response and confirm with a fresh GET.
- `get_available_actions` on a `testing backlog` card lists `accept` (to `acceptance`, lane 42) as available to the agent key; `done` stays blocked behind `human_acceptance`.
- A runner "N new vs develop" count compares the pushed commit with the develop-tip baseline, so a branch that is behind develop can show tests as "new" that it did not break; merge develop first.

## Facts for the next tester
- The dev server is this host; there is no E: drive here, so the "local USB-HDD machine" of the task text is not observable from the dev server. State that as an open question instead of claiming the local load is gone.
- The runner's commit-status call gets HTTP 403 from the <ci-account> token (logged, harmless); the task comment is the record.
- The "agents use the remote runner" instruction lives only in the taskmanager repo's CLAUDE.md; no AGENT_BOOTSTRAP_JW.md exists on this host.

Related: taskmanager-5993 testing lane run (test_confidence 82, held by intent 70), taskmanager-5972 testing lane run.
