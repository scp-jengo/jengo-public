# jengo-agi runtime-state overwrite (task 6231): the self-deploy helper already excludes it, the gap is every other path

Refinement of JengoWork 6231 (board 1, 2026-10-22). Incident 19-21 Oct 2026: live `C:\deployed\jengo-agi\project-configuration.json` replaced by a stale seed (29 ClickUp-era projects), `task-outcomes.json` reset, `appsettings.Local.json` lost TaskIntake.ApiKey earlier (16 Oct).

## What the code actually does today (verified, not taken from the ticket)

- `scripts/self-deploy-helper.ps1` robocopies staging to the live folder with `/XF $runtimeOwned`. That list ALREADY contains `project-configuration.json`, `configuration.json`, `task-cooldowns.json`, `orchestrator-state.json`, `self-deploy-state.json`, `appsettings.Local.json` and others (test: `SelfDeployHelperExclusionTests`). It does NOT contain `task-outcomes.json`, `*-state.json` globs, `mcp-audit.jsonl`, `provider-*.json`.
- Self-deploy staging is a git worktree (`-selfdeploy`), so only TRACKED root JSON can ship: `appsettings.json`, `appsettings.Local.example.json`, `deployment-policies.example.json`, `project-configuration.json`, `prompts.json`. `task-outcomes.json` is untracked, so the in-app self-deploy could not have reset it.
- `JengoAGI.csproj` has no publish exclusion. `Microsoft.NET.Sdk.Web` publishes root `*.json` as Content, so any manual `dotnet publish -o <live>` or folder copy (the host move) ships the stale tracked seed. That is the most likely path of the October overwrite, inferred, not confirmed.
- `ProjectConfigurationService.LoadConfiguration` happily loads any non-empty file; startup `BackfillKnownUrls` then calls `SaveConfiguration`, which persists whatever was loaded. The existing mtime/merge guard (task 4170) detects EXTERNAL edits after load, not a file that was already stale at load. No project-count sanity check exists.
- `BackupService` backs up monitored projects' DBs, not jengo-agi's own state files; no pre-deploy backup of the config exists.

## Spec decisions made in refinement

1. Exclude state files at publish level (csproj `CopyToPublishDirectory=Never`), not only in the helper, and ship the seed under a different name copied only when the live file is missing.
2. Dated `.bak-predeploy-<ts>` copies of three files, verified by content (valid JSON, same project count), last 10 kept (zero-tolerance rule 13).
3. Save guard: refuse a save with >50% fewer projects than the last successful save; the last good count lives in a runtime-owned sidecar (so a deploy cannot reset it); explicit logged override for intentional mass deletes.

## Reusable lesson

When a ticket says "deploy should exclude X", grep the existing exclusion list and its test before writing the spec: here half the ask was already done and the real gap was a different code path. Check the whole chain (publish output, helper, manual copy, loader), then name the unconfirmed root-cause path in Technical notes.

## Tooling notes

- JengoWork's v2 API returned HTTP 429 on a GET and on a comment POST in the middle of a refinement (4 writes in about a minute). The comment did not land on the 429 (checked via GET). A plain retry after other work succeeded; `Start-Sleep` is blocked by the harness, so just proceed to the next useful step and retry.
- The description hard cap (2485) took four trim passes from a 2744-char first draft; draft the Technical notes last and short.

Related: CLAUDE.md in jengo-agi ("project-configuration.json: git copy vs. live copy"), done task "Decide and implement a reconciliation strategy for jengo-agi project-configuration.json".
