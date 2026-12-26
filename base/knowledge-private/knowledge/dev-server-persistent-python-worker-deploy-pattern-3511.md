---
name: dev-server-persistent-python-worker-deploy-pattern-3511
description: How to deploy a persistent Python poller as a supervised Windows Scheduled Task on this dev server, and how to verify a pipeline that's blocked on one human-only credential
---

# Deploying a persistent Python poller on this dev server (task 3511, Avatar Studio render-worker)

Task 3511 needed a Python worker with an infinite `while True: poll(); sleep()`
loop to run continuously on the dev server. There was no existing doc for
"how do I make a script like this survive reboots and crashes here" — only
docs for one-shot/periodic scripts. Found by inspecting existing scheduled
tasks (`Get-ScheduledTask`), not by asking.

## Two different deployment shapes already in use on this host

- **One-shot poller, re-triggered periodically** (e.g. `JengoWAPoller`,
  `C:\tools\wa-reply-poller.py`): `TimeTrigger` with a `Repetition/Interval`
  (e.g. `PT15M`), the script runs to completion and exits each time. Use
  this shape when the script does one pass and returns.
- **Persistent long-running process** (e.g. `Lango`, `JengoAGI`,
  `Jengo-Meeting-Server`): `AtStartup` trigger only, `RestartCount 3` +
  `RestartInterval PT1M` in settings, `MultipleInstances IgnoreNew`,
  `ExecutionTimeLimit` zero/unlimited, principal `SYSTEM`/`ServiceAccount`,
  `RunLevel Highest`. Task Scheduler's own restart-on-failure supervises the
  process; State shows `Running` continuously (not periodic re-runs). Use
  this shape for a script with its own internal poll loop (worker.py here).

Action for the persistent shape: point `Execute` at `cmd.exe` with
`Arguments '/c ""<python.exe>" "<script>" >> "<logfile>" 2>&1"'`, not
directly at `python.exe` — Task Scheduler does not capture a launched
process's stdout on its own, so without the `cmd.exe` redirect wrapper you
get a `Running` task with zero visibility into what it's actually doing.

`New-ScheduledTaskTrigger -Once -RepetitionDuration ([TimeSpan]::MaxValue)`
throws `"The task XML contains a value which is incorrectly formatted"` —
`MaxValue` serializes to an out-of-range ISO8601 duration. Don't combine a
repeating time trigger with `AtStartup` for the persistent-process shape;
`AtStartup` alone (plus the restart settings above) is the correct and only
trigger needed, matching `Lango`'s own working definition exactly.

Deploy location convention: standalone scripts go in `C:\tools\<name>\`,
copied OUT of the git worktree/repo checkout (worktrees are ephemeral, get
deleted after the PR merges) — never point a Scheduled Task's `Execute` at
a path inside `C:\projects\<repo>-<taskId>\`. Secrets (a `config.json` here,
matching the script's own `load_config()` convention) live only in this
`C:\tools\` copy, never committed to the repo.

The generic `services.json`-based watchdog (`C:\ops\watchdog\watchdog.ps1`)
only supervises HTTP-health-check-style services (`Test-Alive` calls
`Invoke-WebRequest -Uri $svc.url`) — it has no code path for a bare
process/task-alive check with no URL. A poll-loop worker with no HTTP
endpoint is NOT a good fit for that watchdog without first extending its
script; Task Scheduler's own `RestartCount`/`RestartInterval` is sufficient
supervision for a crash, just not for a livelock. Left as a known gap
rather than risking an edit to shared watchdog infra for an unclear payoff.

## Verifying a pipeline that's blocked on exactly one human-only credential

The task's own DoD required "a real job processed end-to-end" before
leaving `todo`, but the only missing piece was a valid ElevenLabs API key
(vault is old-format, confirmed live via `GET /v1/user` ->
`invalid_api_key_prefix`; a new key + Pro-plan $99/mo decision is
explicitly human-only, task 3514, `needs input`). Rather than treating the
whole task as unverifiable and parking it with no evidence, each pipeline
stage that does NOT depend on the blocked credential was verified
independently and directly, by importing the worker module and calling its
functions against the real live WP REST API:

- Created a real test job via `POST .../avatar-studio/jobs` and let the
  actually-deployed, actually-running worker claim it through its own live
  poll loop — confirmed `claim` -> attempted `tts` -> correct `fail` with
  the exact expected error message, recorded server-side.
- Called `matting()` directly against a synthetic `ffmpeg`-generated test
  clip (`testsrc`+`sine`, 1 second) to prove the `ffmpeg` extract -> `rembg`
  matte -> `ffmpeg` VP9-alpha re-encode chain actually works on this host
  (it didn't — `rembg` was missing entirely; installing it, `pip install
  "rembg[cpu]"`, pulls in `onnxruntime` as a separate follow-up install,
  and its first real run downloads the ~180MB `isnet-general-use` ONNX
  model to `%USERPROFILE%\.rembg\models\`, cached after that).
- Called `upload()` directly against the live WP media library, then
  deleted the resulting test media item (`DELETE
  /wp/v2/media/<id>?force=true`) to avoid leaving clutter.

This produced real "N of N pipeline stages verified" evidence for the
`implementation_confidence` score and the ClickUp comment, instead of an
unverifiable "implemented but can't test" `feedback` status — the credential
gap only blocks the FINAL stage, not the whole pipeline. General pattern:
when a task's declared blocker is one specific leaf dependency, decompose
the pipeline and verify every stage that doesn't touch that leaf before
concluding nothing can be verified.
