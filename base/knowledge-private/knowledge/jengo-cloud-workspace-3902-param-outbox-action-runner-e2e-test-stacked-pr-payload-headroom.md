---
title: Jengo Cloud Workspace 3902 - a parameterised outbox action (create-git-repo), testing the runner as a real process, stacking on a conflicting predecessor PR, node-payload headroom
source: task 3902 (JengoWork board 31), PR <github-org>/jengo-cloud-workspace#88, 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [jengo-cloud-workspace, service-actions, outbox, privileged-runner, testing, stacked-pr, cloud-init, jengowork]
relevance_to_jengo: Second privileged-runner action and the first with a parameter; the runner-as-real-process test and the payload-size measurement are reusable for every later action or starter-template edit.
---

# 3902 - project repo requests via the approval outbox

## Core claims

1. **A parameter goes in the marker file NAME, never its content.** `create-git-repo.<project>.request` (+ `.status.txt`). The project regex `^[a-z0-9][a-z0-9-]{0,39}$` has no dot, so the first dot splits action from project unambiguously. `findOutboxRequests()` keeps returning keys (strings), so the existing tests stayed valid; `parseRequestKey()` is the single place that decides whether a file name is a whitelisted request. The name is validated at request time (route -> 400), when scanning (invalid names are ignored), before the approval question (a tampered registry entry is failed without ever asking the vault) and once more inside `requestGitRepo()`.
2. **`validateProject()` String()-coerces** (`String(project || "")`), so `{"project":["a"]}` silently becomes `"a"`. A unit test with an array caught it; `sanitizeProject()` now requires `typeof === "string"`. Any wrapper around a coercing validator needs its own type check.
3. **The runner never does the privileged work itself when the provisioner already owns it.** It calls the provisioner's local admin API with the provisioner's shared secret, read from a file only the service account can read. The provisioner stays the only writer of `tenants.json` and the only holder of the Gitea admin token.
4. **The outbox is user-writable, so every request is a human approval - cap it.** 5 open requests per user (route 429, runner skips the surplus until there is room), otherwise one account can flood the approvals inbox with invented project names.

## Testing a script-style runner as a real process

`service-actions-runner.js` runs `pass()` at require time, so it cannot be unit-tested in-process. Pattern that worked (`portal/test/service-actions-runner.test.js`):
- add a config override for every hard-coded path the script uses (`CFG.usersRoot`, default `C:\Users`) - the only production-code change the test needed;
- spawn `node runner.js` asynchronously (NOT `spawnSync`: the fake servers live in the same event loop and would never answer);
- fake vault = a tiny `http.createServer` deciding 200/202/403 from the `reason` query string; fake provisioner records calls (url, secret header, JSON body);
- `waitSecondsPerPass: 0` falls through `|| 60` to a 60 s wait; **use `-1`** (truthy, and makes `passEnd` already past) so pending states return at once;
- run three passes (pending stays pending and is not duplicated; a later human approval executes exactly once);
- **mutation-check the test**: temporarily make `pending` count as approved, or drop the runner-side validation, and confirm the test fails. It passed on the first run, which is exactly when to distrust it.

## Stacked PR on an open, conflicting predecessor

Task said "PR #83 merged, or stacked on its branch". #83 was OPEN and CONFLICTING with develop (provisioner.js + AGENT_PROGRESS.md). Choice: branch from the predecessor's remote branch and open the PR **with that branch as base**, so the diff is only this task; do NOT merge develop into the stack (it would drag in and duplicate #83's conflict resolution). Dry-run `git merge-tree --write-tree origin/develop HEAD` and confirm the conflicting files are exactly the predecessor's own set. State the retarget step in the PR body and ClickUp comment.

## Node payload headroom (starter template edits are not free)

`templates/knowledge-starter/CLAUDE.md` ships in the **non-core** node payload, which is gzip+base64 inside cloud-init `user_data` capped at 30 000 B (`USER_DATA_MAX` in `provisioner/provisioner.py`). Measured with `render_node_cloud_init` (params: every `{{X}}` placeholder filled, **`CORE_ARTIFACT_URL` must be empty** - a dummy "x" flips it to core mode, which drops the starter from the payload and makes before/after identical): develop dedicated 30 092 (already over), pool 28 483; #83 branch pool 29 555; with a 426-char CLAUDE.md line pool 29 707. A first draft of ~950 chars left 29 B headroom and was cut down. Core mode (production) does not ship the starter. Measure before and after any edit to `templates/knowledge-starter/` or `image/`.

## JengoWork gate: status -> review needs a fresh comment

`PUT status=review` returned `422 {"gate":"comment","missing":["comment"]}` although a "Started" comment existed (posted before the move to `busy`). Post the completion comment BEFORE the review PUT, then send `implementation_confidence` + `status` together. Comments cannot be deleted, so order matters.

## Connections

- `knowledge/jengo-cloud-workspace-node-git-wiring-secret-delivery-and-user-data-headroom-3900.md` (same 30 KB budget, from the node side)
- `knowledge/jengo-cloud-workspace-central-gitea-per-tenant-org-restricted-bot-1586.md`, `knowledge/jengo-cloud-workspace-gitea-deploy-3899-live-provisioner-lacks-code-and-no-backup-schedule.md`
- `knowledge/jengowork-testing-status-server-blocked-review-is-ceiling.md` (status gates)
- `knowledge/bash-tool-quoted-heredoc-halves-backslashes-use-write-tool-scripts.md` (cost me three failed patch scripts in this session)

## Actionable takeaways

- New privileged action = entry in `ACTIONS` + a `resolveExecutionTarget` branch + a runner branch; keep the whitelist and validators in `lib/service-actions.js` so route, runner and tests share them.
- Before touching the starter template, run the payload-size script; keep the addition under ~150 B compressed.
- Never claim "no execution without approval" from a code read - run the runner against a fake vault.
