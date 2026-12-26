---
name: dev-server-ops-scripts-untracked-c-ops-disk-maintenance-refinement-3832
description: Task 3832 (board 44) asked to move the dev server's disk-maintenance job into a repo "like watchdog.ps1 in jengo-live-meeting/ops" - but watchdog.ps1 is not in any repo, C:\ops is not a git repo, and the job had never run yet; refined with jengo-registry-machine/ops/dev-server as the default home
metadata:
  type: project
---

Refinement of JengoWork task 3832 (2026-09-20, follow-up to the 20-09 C: disk incident).

**What was live (checked, not trusted from the ticket):** `C:\ops\watchdog\disk-maintenance.ps1` + `.cmd`,
schtask `Jengo-Disk-Maintenance` (Ready, next run 2026-09-21 05:00, `LastTaskResult 267011` = never run,
no `disk-maintenance.log` yet). Rules: thresholds 15/10/5% (5% writes `DISK-CRITICAL.flag` + Event ID 9905),
retention C:\Temp >14d, user/Windows temp >7d, newest 2 `jengo-portal.bak-*`, npm-cache >5 GB,
task clones >21d only when `git status` clean and no unpushed commits.

**The ticket's premise was wrong.** "Bron hoort in jengo-live-meeting/ops (net als watchdog.ps1)":
`C:\ops` is not a git repo, `jengo-live-meeting` has no `ops/` folder on any current ref, and the
`sync/deployed-state-2026-08-28` snapshot branch does not carry one either. This is the same gap flagged
(but left unactioned) in [[jengo-live-meeting-branch-reconciliation-3290-live-server-verify]]:
the watchdog and everything under `C:\ops` has only `.bak-<date>` copies next to it.
The `<jengo-root>\_disk_maintenance.ps1` copy the ticket cites is on the owner's PC; this host has no E:.

**Decision taken (not bounced to needs input):** default home = `<github-org>/jengo-registry-machine`, folder
`ops/dev-server/` (already holds SERVER_INFRASTRUCTURE.md / services-registry.json, trunk `master`, direct
push, no new repo, no coupling to an unrelated app repo). Scope widened to also commit `watchdog.ps1` and
`services.json` (same untracked folder). NEVER commit `C:\ops\watchdog\secrets\` (holds `*.token` files).
Alternatives named in the description: new ops repo, or `jengo-live-meeting/ops`.

**Reusable lessons**
- When a ticket says "put X where Y already lives", verify Y is actually tracked before naming a repo:
  `git ls-tree -r origin/<branch> --name-only | grep <dir>` on every candidate ref, plus `git -C <dir> rev-parse`
  on the live directory. Here Y was untracked, which changed the scope.
- A freshly-installed schtask can be "documented as working" with zero runs; read
  `Get-ScheduledTaskInfo` (`LastTaskResult 267011`) and make the first real run a Done-when item.
- The local `jengo-live-meeting` clone's `origin` URL embeds a dead PAT (fetch fails with "Invalid username
  or token"); use the <ci-account> vault PAT / SSH alias for anything that needs the network there.

Related, not duplicates: task 3830 (incident leftovers; its clone-retention outcome may change rule 5 of the
script - edit via the repo afterwards) and 3831 (paramiko banner timeouts under I/O load).

**Update 2026-09-24:** implemented in PR #4, see [[dev-server-disk-maintenance-and-watchdog-versioned-in-registry-machine-ops-3832]].
Two statements above were wrong at implementation time: the repo's default branch is `main` (`master` is a second, diverged line that agents push registry
bookkeeping to), and the job had already run four times (`LastTaskResult 0`).
