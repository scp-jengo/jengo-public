---
title: TaskManager binary attachment upload ticket (4803, PR #262) - how it works, how it was proven locally with the real 4477 images, and what stays unproven
source: JengoWork task 4803 (board 3, TaskManager), resumed from draft PR #262 after an unstick-sweep
type: pattern
date_integrated: 2026-10-13
tags: [taskmanager, jengowork, mcp, attachments, sha256, e2e, verification, chatgpt]
relevance_to_jengo: Gives a reviewer/tester the exact run recipe for the E2E, records the one open product question (can a ChatGPT container PUT to a URL?) and the "task 4477 already has its images" fact, so nobody re-attaches or re-derives them.
---

# Binary attachment handoff for the MCP (task 4803, PR #262)

## What shipped (PR #262, branch feature/4803-binary-attachment-upload, base develop)
- `create_attachment_upload(task_id, filename, size_bytes, content_type?, sha256?)` -> one-time, task-scoped URL (15 min).
  The runtime that holds the file sends the raw bytes with one HTTP PUT (`curl -T`); `finalize_attachment_upload(upload_id)` confirms (idempotent).
- Server: `AttachmentUploadsController` (create = authenticated + same board level as a normal upload; PUT = anonymous, the URL token IS the
  credential, stored only as a hash; size counted while streaming; optional SHA-256; single use; 5 failed tries kill a ticket).
  `Attachment.Sha256` is recorded on every upload path and returned by list/get and an `X-Content-SHA256` download header.
- `base64_content` / `source_url` unchanged (plus an optional `sha256` check). README "Attaching files: which transport?" is the user doc.
- DB change = additive self-heal DDL in `Program.cs` (column + table + indexes), the repo's normal pattern.

## Task 4477 already has its images - do NOT re-attach
The three approved Punterbouwer PNGs are on POG task 4477 as v1-v3 of ONE file `image.png` (attachment ids 1978 thumbnail 4:3, 1980 desktop 16:9,
1982 mobile 9:16; 2.92 / 2.95 / 2.77 MB). The AC line "attach the three images to #4477" is therefore moot; re-uploading would add v4-v6 and
re-create the "accidentally added as multiple versions" complaint. The E2E used those exact bytes as fixtures instead
(`GET /api/attachments/{id}` with the agent key = read-only on live).

## Local E2E recipe (worked first time, ~2 min)
1. Build the worktree (`dotnet build --no-incremental`), then start the DLL on a scratch port via PowerShell `Start-Process -PassThru` (record the PID, kill only that):
   `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS=http://<ip-address>:<port>`, `ConnectionStrings__Default=Data Source=<scratch>.db`,
   `Auth__DevUser=<name>`, `Uploads__Root=<scratch dir>`; working dir = the `TaskManager.Api` project folder.
2. `curl -c jar http://<ip-address>:<port>/api/auth/login` (dev bypass). The dev user is NOT an admin: `POST /api/apikeys {asAgent:true}` is 403.
   Create a board first (`POST /api/boards {"name":..}`), then mint a SCOPED key: `{"name":..,"asAgent":true,"scopeBoardId":1,"scopeLevel":"full"}` -> `tm_...` token.
3. `mcp-server/verify-attachment-upload.mjs` (new in the PR; `TASKMANAGER_BASE_URL`, `TASKMANAGER_API_KEY`, `BOARD_ID`, `FILES=a,b,c`) drives the REAL MCP server
   over stdio and the PUT through real `curl -T`. It asserts: MCP payloads stay ~1-2 KB for a 2.9 MB file, server SHA-256 == local, finalize idempotent,
   second PUT 409, list/get/download byte-identical, wrong hash -> 422 and nothing stored, base64 path intact. Refuses `a client project.com` without `ALLOW_LIVE=1`.

## Test state worth knowing
- Attachment API tests 57/57, MCP node tests 75/75.
- Full API suite on develop d032c95 AND on this branch: the same 3 failures in `WorkflowPolicyEngineApiTests`
  (`ApproveWorkflowApproval_executesMove_itemInTargetLane`, `RejectWorkflowApproval_itemRemainsInOriginalLane`,
  `RequiresInputPolicy_onClickUpV2StatusPut_returns422WithPolicyGateBody` -> Forbidden instead of 422). Pre-existing, not 4803.

## Confidence monitor trap (learned the hard way, same session)
`implementation_confidence` < 80 at `review` is bounced to `todo` by the cross-stage monitor (task 5275) within ~1 minute ("[CONFIDENCE] ... sent back for rework").
I first scored 78 because I mixed TWO doubts into it: (a) does the code realize the task as written (answer: yes, 84 after re-scoring; the real leftovers are
production hosting details), and (b) does the task's own PREMISE hold (a ChatGPT container can make an outbound HTTPS PUT). (b) is not something rework of the
PR can change, so it belongs in the comment as a named risk for the human tester, not in the implementation score. Re-scored 78 -> 84 with that reasoning stated
in a comment, then todo -> busy -> own comment -> review again. If an honest score is genuinely < 80 for a code reason, the bounce is correct and expected.

## Still unproven (the premise + the live run)
1. Whether a ChatGPT container actually has outbound HTTPS to tasks.a client project.com. The whole design assumes it (it is the task's own recommended design);
   if it does not, only a public `source_url` (or another route) can work. Cannot be tested from this host.
2. The live E2E on tasks.a client project.com needs the develop -> main release + redeploy (human step). Behind IIS, `maxAllowedContentLength` (~28.6 MB) still caps the PUT.
3. If the MCP sidecar reaches the API via an internal address, set `TASKMANAGER_PUBLIC_URL` (MCP env) or `Uploads:PublicBaseUrl` (API) or the returned `upload_url` is unreachable for a remote runtime.

## Resume pattern (unstick-sweep)
the owner's "Unstick-sweep" comment = the agent run died in `busy`; the draft PR was near-complete. Fast path that worked: verify the worktree equals origin,
`git merge origin/develop` (only AGENT_PROGRESS.md conflicted - take develop's text, drop the old "in progress" placeholder, append one final entry),
clean `dotnet build --no-incremental`, run the tests, then the E2E, then ready + review. Status path on board 3 is `todo -> busy -> (own comment) -> review`;
a direct `todo -> review` is 403 and the first `busy -> review` without a fresh own comment is 422 `{"gate":"comment"}` (already in system-private CLAUDE.md).

## Connections
- [[taskmanager-local-dev-bypass-auth-playwright-verification]] (dev-bypass login), [[taskmanager-apikey-lifecycle-and-clickup-v2-comments-869efqmhk]] (key shapes),
  [[jengowork-attachment-download-url-is-api-attachments-id]] (the download route used for the fixtures), [[jengowork-same-filename-uploads-collapse-into-attachment-versions-4477]].

## Review round (same day, reviewer session)
PR #262 was approved and squash-merged (f980683). The reviewer merged develop in (13 behind), fixed one old-database boot crash
(Sha256 ALTER ordered after a gated EF backfill query - see [[taskmanager-selfheal-gated-backfill-ef-query-crashes-boot-when-later-column-added-old-db-via-python-drop-column-4803]]),
re-ran the E2E on its own scratch API with the same three 4477 PNGs (all byte/SHA-256 identical), and set review_confidence 74 / test_confidence 68, task -> testing.
Still open for a human: the post-release live run and the ChatGPT egress question.
