# TaskManager 5523 - /mcp sidecar sync in the build agent: three traps found while doing it

Task 5523 (JengoWork board 3): "deploy the MCP connector so agents can set quoted_cost". The capability was
already live (see the claim comments); the real residual was done-when 3, "the sidecar deploy step is part of
the standard deploy pipeline". Round 1 (PR #443) only changed a docstring and pointed at an untracked
`_deploy_now.py`; review bounced it (review_confidence 30). Round 2 put the step in the tracked pipeline.
PR #443 squash-merged 5d53c3a by the owner minutes after the push; task ended at `testing`.

## Where the pipeline really is
- The hourly deploy of `main` is `scripts/server/build-agent.py` (scheduled task TaskManagerScheduledDeploy,
  clone at `C:\buildagents\taskmanager`). `mcp-server/` is the one piece it never deployed; `_deploy_mcp.py`
  (repo root, tracked) does it and reads the same `.secrets.json`.
- A script that is "untracked by design" cannot satisfy a "part of the standard pipeline" done-when: nobody can
  review it and it dies with the worktree. Check `git ls-files` for the file a PR claims before trusting it.
- The agent deploys `main`, and the process that ships a change still runs the OLD script, so a new pipeline step
  first runs on the NEXT run. Make the no-change path able to catch up (`retry_mcp_sidecar`: if `mcpSidecar` is
  not `success` for the deployed commit, sync then). Same caveat as the version stamp (task 4599).

## Trap 1 - build-agent `run_step` timeout is not enforced
`run_step` reads `for line in proc.stdout` and only THEN calls `proc.wait(timeout=...)`. A child that hangs
with its pipe open is never killed, the build lock is held forever and every later deploy is blocked. Found
by a unit test that ran a stub sleeping 30s with timeout=1 (it returned OK after 30s). Fix for a new non-fatal
step: `run_bounded_step` - child writes straight to the log file (`stdout=lf`, no pipe) under `subprocess.run(timeout=)`.
Deliberately NOT changed for the build/test steps: enforcing their 900-1200s timeouts could newly fail slow but
working deploys (the backend suite takes 5-9 minutes). Any "non-fatal extra step" in a lock-holding scheduled
script needs a REAL timeout, otherwise "non-fatal" only covers crashes, not hangs.

## Trap 2 - `nssm status` is UTF-16
Over SSH it arrives as `S E R V I C E _ R U N N I N G` (a space or NUL between every letter), so
`"running" in status.lower()` is False for a healthy service. `_deploy_mcp.py` had that latent check (it only
printed a warning). The first version of my exit-code fix reused it and would have recorded every sync as
failed; unit tests with an idealised `SERVICE_RUNNING` passed. A live read-only `_deploy_mcp.py --check` through the
new runner caught it. Compare on letters only (`"".join(ch for ch in s if ch.isalnum() or ch == "_")`).
Lesson: when a unit test uses a hand-written stand-in for external output, run the real command once.

## Trap 3 - exit code 0 on a dead service
`_deploy_mcp.py` returned 0 even when the service never started, so "record the result of the sidecar step" would
have recorded false successes. Make the script's exit code truthful (running AND /health ok) before wiring it
into a pipeline that trusts it. Also run it with `python -X utf8`: it echoes remote output and a cp1252
`UnicodeEncodeError` mid-deploy would leave the service stopped.

## Status-machine facts met on the way (board 3)
- `todo -> review` is not an allowed transition; go `todo -> busy -> review` (the busy hop worked).
- A prior low `review_confidence` (30 < 80) puts the task under a human-approval hold: the PUT to `review` is
  refused ("agents cannot advance it until a human approves", task 5265). I moved to `needs input` with the
  one-line ask - and within minutes the owner had merged the PR AND raised review_confidence to 85. Before parking
  on a hold, re-read the live PR state (`gh pr view --json state`) and the task: a human may already have acted;
  I then posted a correction comment and moved to `testing` (merged code, post-release verification left).
- The PR branch is deleted on merge: `git fetch origin <branch>` failing with "couldn't find remote ref" is the
  quickest hint that the PR merged.

## Related
- knowledge/taskmanager-mcp-sidecar-deploy-and-live-verify-4435 ("mcp-server/ is the one piece the build agent never deploys")
- version-stamp precedent for "first run uses the old agent script": task 4599
- gh on <ci-account> repos: token from `git credential fill`; knowledge repo local clone diverged - push from a scratch clone.
