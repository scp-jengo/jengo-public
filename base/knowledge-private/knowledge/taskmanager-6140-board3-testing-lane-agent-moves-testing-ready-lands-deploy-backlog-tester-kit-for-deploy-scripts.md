---
title: Board 3 testing lane - an agent finishes with testing ready (lands in deploy backlog), plus the tester kit for a vault-credential deploy script
source: JengoWork task 6140 (taskmanager PR #616, _deploy_mcp.py vault-based SSH creds), testing dispatch 2026-10-20
type: pattern
date_integrated: 2026-10-20
tags: [taskmanager, board-3, testing-lane, test-confidence, deploy-backlog, tester, vault, negative-control]
relevance_to_jengo: a testing dispatch arrives wearing the TODO template; the finish move, the score gate and a safe way to test a prod-facing deploy script are not obvious from the prompt.
---

# 1. Testing lane routing on board 3 (extends [[taskmanager-5972-board3-review-lane-agent-moves-review-ready-lands-testing-backlog-todo-template-reaches-review-dispatch]])

Dispatch signal: the prompt is the TODO template, but the transition line reads `review ready -> testing backlog`
and the description is the tester role text. Read the live status first (`GET /api/v2/task/{id}` -> `status.status`
= `testing backlog`).

Lane table from `GET /api/boards/3/swimlanes` (`allowedTransitions` are lane ids):

| lane | kind | agent may go to |
|---|---|---|
| testing backlog (41) | intake | execute backlog (37, a failed test) / testing ready (1774, a pass) |
| testing ready (1774) | ready | deploy backlog (1633) |
| acceptance (42) | testing | execute backlog / done / accept obsolete (human lane) |

Finish move that worked (task 6140): ONE `PUT /api/v2/task/{id}` with
`{"test_confidence":85,"test_confidence_reason":"...","status":"testing ready"}` -> HTTP 200, no `err`, and the
response body already read `status = deploy backlog` (the ready lane auto-advanced, same mechanism as
`execute ready -> review backlog` and `review ready -> testing backlog`). Read the status off the PUT response, not
the one you asked for. Pre-check `advance_hold_stage` (null here); a non-null hold means the 403 case documented in
[[jengo-calendar-5684-testing-lane-verify-hold-stays-after-score-raise-hybrid-real-backend-harness-stale-toast]].
Score order: post the evidence comment first, then score + status in the same PUT.

# 2. Tester kit for a deploy script that reads prod credentials (all read-only against prod)

- Fresh `git worktree add --detach C:/projects/test-<id> origin/develop` from the base clone; never reuse the
  author's `taskmanager-<id>` worktree. Remove it (and the generated secrets file) at the end.
- No checkout holds `.secrets.json` by default. The orchestration env carries `VAULT_API_KEY`, so
  `python scripts/server/sync-secrets-from-vault.py` works as-is and is itself part of the thing under test (vault entry -> ssh.user/password, host fixed in the script). It prints the first 3 characters of each
  value: run it with stdout sent to /dev/null and check the exit code and key presence only.
- `python _deploy_mcp.py --check` is the safe live probe: SSH connect, `nssm status`, `curl /health`, exit code 0 only
  when running+healthy. Never run the real deploy as a tester.
- Independent harness outside the repo (`C:/temp/t<id>_tester_harness.py`, run with `python -I`): fake `paramiko`
  module, `SECRETS_FILE` pointed at a temp file, sentinel password asserted absent from every printed line and
  error message, `FakeClient` that records connect args and canned `exec_command` output, `main()` driven via
  patched `sys.argv` + `time.sleep`. 20 cases covered creds pass-through, each missing/empty/invalid secrets shape,
  `--check`/`--help`/unknown flag exit codes, and the mocked full deploy healthy/unhealthy.
- NEGATIVE CONTROL: run the same harness against the pre-change file (`git show <parent>:_deploy_mcp.py` into a
  temp dir). 6/20 passed there, so the harness discriminates. Two of the failures were artefacts (the temp copy has
  no `mcp-server/` next to it); say so rather than counting them as signal.
- Real-process negative: strip `ssh.user`/`ssh.password` from the generated file, run `--check`, expect exit 1 and a
  message naming the missing fields; restore the file.
- Public side: unauthenticated `POST <internal-url>` -> 401 (caller-key model, task 4282).

# Reuse

A testing dispatch on a merged ops/deploy script: score only what ran (here 85: everything except the real upload +
restart), name the unexercised part and the owner decisions in the single evidence comment, finish with
`testing ready`. Related: [[taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready-review-status-missing-orphan-worktree-adopted]].
