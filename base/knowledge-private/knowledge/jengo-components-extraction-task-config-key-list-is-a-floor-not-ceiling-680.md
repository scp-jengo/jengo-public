---
name: jengo-components-extraction-task-config-key-list-is-a-floor-not-ceiling-680
description: When a jengo-components extraction task's Done-when list names specific interface members or config keys a ported service needs, treat that list as a floor, not a ceiling — the source file usually has more jengo-agi-specific hardcoded literals (default paths, binary names) than the task author checked for. Also documents a genuine tension between a "How to test" grep-for-jengo-agi-hits check and a "How to review" unmodified-companion-script requirement.
metadata:
  type: project
  task: 680
  date: 2026-09-29
---

# jengo-components extraction: task's named interface/config list undercounts real portability needs

## What happened

Task 680 ported jengo-agi's `SelfDeployService.cs` into `jengo-components/dotnet/deployment/`.
The Done-when list named exactly two interfaces to replace `AgentCoordinator`/`OrchestrationService`,
specifying `IsPaused` and `GracefulShutdownAsync()` for the latter — but the real source also calls
`_orchestration.IsShuttingDown` (`if (_orchestration.IsPaused && !_orchestration.IsShuttingDown)`),
which the task text never mentioned. Omitting it would have left the interface unable to compile
against the actual call site.

Separately, the task's Done-when list named six required config keys (SourceRepoPath, WorkTreePath,
TargetPath, ScheduledTaskName, Branch, ThrottleHours) — but the real source also hardcoded
jengo-agi-specific literals as DEFAULTS for two more things the config-key list never named:
`PublishProjectPath ?? Path.Combine(WorkTreePath, "JengoAGI.csproj")` and a bare literal
`"JengoAGI.dll"` used for the post-publish freshness check. Both are genuinely jengo-agi-specific
and can't carry over to a portable component; both needed new config keys
(`MainProjectFileName`/`MainBinaryName`) the task author never named.

## Why this happens

Task authors write the Done-when list from a review/skim of the source file's *structure*
(constructor signature, obvious config reads via `_config["..."]`) rather than an exhaustive grep
for every jengo-agi-specific literal embedded as a fallback default. A property like
`private string TargetPath => _config["SelfDeploy:TargetPath"] ?? @"C:\deployed\jengo-agi";` reads,
at a glance, as "a configurable value" — the hardcoded fallback is easy to miss unless you're
specifically hunting for portability blockers.

## Actionable takeaway

When extracting a jengo-agi service to jengo-components, don't just implement the task's literally
named interface members/config keys and stop. `grep -n "AgentCoordinator\|OrchestrationService"` for
the interface surface (per this cluster's usual "How to test" instruction) AND separately
`grep -rni "jengo-agi\|JengoAGI"` the whole source file for hardcoded literal defaults — every hit
outside a crediting doc-comment is either a member the task's interface list forgot, or a config
default the task's config-key list forgot. Add what's genuinely needed, and say so explicitly in the
PR/README ("the task didn't name this, but X is genuinely required because Y") rather than silently
matching only the literal list — a reviewer can push back on an addition, but can't push back on an
omission they don't know exists.

## A genuine, unresolved tension: "How to test" (grep-clean) vs "How to review" (unmodified script)

This cluster's tasks (680 and likely siblings 703/689/722) pair a companion non-C# script
(here, `self-deploy-helper.ps1`) with the C# service. The "How to test" instruction typically reads
"grep the new files for JengoAGI/... — no hits outside a doc-comment crediting the source" (plural
"files", implying the companion script too), while "How to review" typically reads "confirm ... the
helper script is unmodified."

These conflict whenever the companion script has real jengo-agi-specific hardcoded literals in its
own executable code (not just comments) — here, `self-deploy-helper.ps1` hardcodes `JengoAGI.dll`
and `JengoAGI.staticwebassets.runtime.json` for its own post-copy verification and static-asset
patch. Keeping the script byte-identical (satisfying "How to review") means it fails a literal
reading of the "How to test" grep-clean check; editing it to genericize those two literals would
satisfy "How to test" but violate the explicit "unmodified" instruction.

**Resolution used on 680:** kept the script byte-identical (the more specific, explicit instruction
wins over the more general grep-clean one), and documented the resulting limitation plainly in the
component's README under its own "Known limitation" heading, rather than silently doing either.
This is a defensible default for the next sibling that hits the same shape of conflict — but it's a
judgment call, not a rule; flag it explicitly in the PR body either way so a reviewer can override.

## Connections

- [[jengo-components-shared-worktree-base-clone-deleted-breaks-all-worktrees-682]] — a sibling task
  in the same extraction cluster, same day; that doc covers the worktree-infrastructure failure mode
  (base repo directory deleted), this one covers a task-content/scope-completeness failure mode.
  Both are "the task's stated scope was narrower than what was actually needed" in different senses.
