---
title: Reviewing a Windows-service/pilot-infra PR — verify via live OS artifacts, and vault-api.py doubles as an independent vault-truth channel for passwordmanager
source: JengoWork task 491 (Password Manager board), PR #68 review, 2026-09-05
type: pattern
date_integrated: 2026-09-05
tags: [review, verification, windows-service, iis, scheduled-tasks, vault, passwordmanager, orchestration-host]
relevance_to_jengo: reusable review checklist for any "Windows service renders/writes to local files, backed by a new pilot IIS app pool/site or scheduled task" task, plus a generalizable trick for verifying passwordmanager PRs specifically
---

# Reviewing a Windows-service/pilot-infra PR — verify via live OS artifacts

## Core Claims

1. When a task's acceptance criteria include "a newly created, non-production IIS app pool /
   scheduled task", a diff-only review (reading `RenderSpecRunner`, `DpapiRenderStateCache`,
   `install-service.ps1`, etc.) can confirm the CODE is correct without confirming the PILOT
   actually exists and is live. On this orchestration host, that pilot infrastructure is cheap
   to check directly, independent of the PR's own claims:
   - `Get-ScheduledTask -TaskName <name>` (PowerShell) — confirms a scheduled task exists and its
     `State` (e.g. `Ready`).
   - `& "$env:WINDIR\System32\inetsrv\appcmd.exe" list apppool "/name:<name>"` and
     `list site "/name:<name>"` — confirms an IIS app pool/site exists and is `Started`, without
     the `WebAdministration`/`IIS:\` PSDrive's known compat-shim read failures on this host (see
     `[[passwordmanager-vault-render-agent-491-iis-scheduledtask-gotchas]]`).
   - Reading the actual rendered output file(s) and any heartbeat/log file the pilot's own
     scheduled-task action writes — confirms the pilot fixture is genuinely consuming
     agent-rendered state, not just present-but-idle.
2. This is a stronger, cheaper verification than re-running the PR's own build/tests a second
   time: it independently corroborates the AGENT_PROGRESS.md narrative ("confirmed live end to
   end against the vault...") using OS state the implementer's own session left
   behind, rather than trusting the prose.
3. For `owner/passwordmanager` specifically: `jengo-system-private/tools/vault-api.py`
   (normally used to fetch Jengo's OWN secrets — ClickUp/taskmanager API keys, etc.) talks to
   the vault service — the exact same vault instance the passwordmanager app itself IS.
   This gives a free, independent, code-path-bypassing way to verify a passwordmanager PR's live
   claims about its own vault (e.g. "created a demo credential, rotated it during
   verification") via `vault-api.py project-creds <projectId>`, without touching the PR's own
   `VaultClient`/`ApiKeyAuthHandler` code at all — a genuine second, independent channel to the
   same ground truth, not just re-reading the same claim through the same code path.

## Key Concepts

- **OS-artifact verification**: for any task whose deliverable is "a running service/process
  writes files an OS-level consumer (IIS, Task Scheduler, another process) reads", the OS itself
  is a queryable source of truth (`Get-ScheduledTask`, `appcmd list`, file mtimes/content) that
  exists independent of the PR's own code and the implementer's own narrative — cheaper and more
  convincing than re-deriving the same conclusion from source reading alone.
- **Coincidental shared-infrastructure verification channel**: `vault-api.py`'s SERVICES mapping
  and general `project-creds`/`credential` subcommands happen to point at the exact same backend
  the PR under review also targets. This is specific to passwordmanager (Jengo's own vault IS
  the app being reviewed) but the general principle — "does Jengo have an existing, unrelated
  tool that happens to talk to the same system this PR modifies?" — is worth checking before
  falling back to re-running the PR's own build/tests as the only verification path.

## Architecture / Mechanism

Concretely, for task 491 (PasswordManager.Agent Windows-service render pilot):
1. `dotnet build`/`dotnet test` on the PR head (39/39 passing) — confirms the CODE is correct.
2. `python vault-api.py project-creds | grep -A5 "<id>"` — confirmed credential
   ("PM-Agent-Pilot-Demo (safe test value, task 491)") exists, with notes confirming it was
   created and rotated for this exact task — independent of any file the PR's own tests touch.
3. `Get-ScheduledTask -TaskName PMAgentPilotTask` → `State: Ready`; `appcmd list apppool
   /name:PMAgentPilotPool` → `state:Started`; `appcmd list site /name:PMAgentPilotSite` →
   `state:Started` — confirmed the pilot infra genuinely exists and is live on this host, not
   just described in a PowerShell script the reviewer never ran.
4. `Get-Content C:\PMAgentPilot\rendered\pilot-demo.env` / `...\site\index.html` — both files'
   `DEMO_USERNAME`/"Current demo username" values matched vault credential's live `Username` field
   EXACTLY (`pilot-agent-rotated`), corroborating steps 2 and 3 against each other independently.
5. `Get-Content C:\PMAgentPilot\logs\heartbeat.log -Tail 5` — showed real, timestamped, 5-minutes-
   apart entries from the scheduled task's own action script, each redacting the secret value to
   a 4-char preview — confirming the "zero vault code in the pilot fixture, raw secret never
   logged" acceptance criterion live, not just by reading the script's own redaction logic.
6. `Get-Process -Name "PasswordManager.Agent"` → no result — confirmed the implementer's own
   disclosed judgment call (never registered the actual Windows Service on this shared host) was
   honored: no orphaned background process left running.

All six of these checks are independent of, and corroborate, the PR's own AGENT_PROGRESS.md
narrative and unit tests — none of them re-run the PR's own code path.

## Implications for Jengo

- Add "check for live OS artifacts" as a standard step whenever reviewing any task whose Done-
  when criteria mention a Windows Service, IIS app pool/site, or Scheduled Task — these leave
  cheap, independently-queryable state on the same shared orchestration host the review runs on.
- Before assuming the only way to verify a passwordmanager PR's vault-facing claim is to spin up
  the reviewed code itself, check whether `vault-api.py` (or any other existing Jengo tool) already
  talks to the same backend — it frequently does for this specific app, since Jengo's own secret
  management IS passwordmanager's vault.

## Connections to Existing Knowledge

- Builds directly on `[[passwordmanager-vault-render-agent-491-iis-scheduledtask-gotchas]]` (the
  implementer's own session notes on `appcmd.exe` vs `WebAdministration`, DPAPI scope, and the
  stale "no develop branch" task note) — this doc is the REVIEWER-side complement: how to verify
  the pilot that doc describes building, independent of trusting it was built correctly.
- Distinct from `[[review-implementer-unreachable-site-claim-check-vault-project-creds-first]]`
  (that doc is about falsifying a NEGATIVE "couldn't verify, no credential" claim for an
  UNRELATED site) — this is about using the SAME vault-api.py tool as a positive, independent
  corroboration channel for a PR whose own subject IS that vault.
- Related to the review protocol's general VERIFICATION GATE principle (build+test alone is
  necessary but not sufficient for infra/OS-level acceptance criteria) — this is a concrete
  worked example of what "independent verification" looks like for a Windows-service/pilot-infra
  task specifically.

## Actionable Takeaways

- For any future "render/sync X into a local file via a background service" task with a pilot
  IIS/Scheduled-Task acceptance criterion: `Get-ScheduledTask`, `appcmd list apppool|site`, and
  reading the rendered output + any log file are all free, fast, and independently convincing —
  run them before or alongside re-running the PR's own test suite, not instead of it.
- For passwordmanager specifically: `vault-api.py project-creds <projectId>` is a standing,
  reusable independent-verification channel for any PR claiming to have created/rotated a vault
  credential — reach for it before assuming the only path is running the reviewed code itself.
