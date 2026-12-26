---
name: lango-board64-workspace-tasks-cross-repo-premise-3297
description: Lango board-64 has a second task family ("Workspace:"-prefixed, tasks 3294-3298) that is NOT ADR-derived from Lango's own docs/adr/*.md like the rest of the board - it tracks cross-project jengo-cloud-workspace rollout work, so its premises must be checked against that OTHER repo's docs and live infra state, not Lango's
metadata:
  type: project
---

[[lango-board64-preauthored-adr-descriptions-exceed-charcap]] and
[[lango-3135-preauthored-premise-stale-live-infra-check]] established that Lango board-64
backlog tasks are pre-authored from `C:\projects\lango\docs\adr\*.md`, and that an infra-state
claim in one of them needs a live check against the machine, not just the repo, to catch
drift. Task 3297 ("Workspace: team onboarding flow...") extends this with a variant those docs
don't cover: some tasks on this SAME board aren't about Lango at all.

**The tell:** title prefix. Tasks 3294-3298 are all prefixed `Workspace:` or `Lango: register
jengo-workspace target...`, not named after a Lango ADR. Reading them, they track the rollout
of `<jengo-root>-cloud-workspace` (a separate product - per-customer hosted Claude Code
workspaces) onto Lango's board because Lango is meant to eventually broker its session traffic
(task 3294). Their premises reference THAT repo's own state, not Lango's.

**What this meant for 3297 in practice:** its description said "Pilot = a team member, then widen" and
named a hard predecessor, task 3296 ("per-user process isolation before any team member gets a
session"), itself still `backlog`. A live check on this host (it IS the dev-VPS, see
[[dev-server-ip-is-localhost]]) found the real state had moved well past that
framing:
- `Get-ScheduledTask` showed NINE live `JengoWorkspaceBackend<Name>` tasks (a team member, a team member,
  a team member, a team member, a team member, a third party, other users, plus admin) - not a one-person pilot.
- `C:\jengo-portal\tenants.json`/`workspace-map.json` had all nine IAM-mapped with roles/tenant.
- `Get-Acl`/`net localgroup JengoWsUsers` confirmed a DENY FullControl NTFS ACE for the whole
  group on `<jengo-root>` AND on literally every other folder under `C:\projects` - i.e.
  task 3296's own declared scope (per-user isolation) was ALSO already live, making the stated
  hard predecessor itself stale.
- `jengo-cloud-workspace/docs/admin-user-management.md` (dated "v1, live 2026-09-05") documents
  a full admin-UI + provisioner that already automates Windows-account creation, IAM linking,
  and own-Claude-Code-login setup end to end - this is a mature shipped system, not a manual
  recipe still to be built.

**The part that genuinely WASN'T done, found only by reading `provisioner.js` itself:** the
provisioner's only git action is `git init` on the user's curated identity tier
(`C:\Users\<name>\jengo`, `provisioner.js` ~line 205) - it never clones any product/client repo.
Combined with the blanket NTFS deny on all of `C:\projects`, an onboarded team member today has
zero access to any actual codebase. That is the real remaining gap "GitHub clones scoped to
responsibility" was pointing at, and the refined spec was narrowed to exactly that.

**Generalizable rule:** on a board that is mostly single-repo-ADR-derived, don't assume every
task on it shares that repo as its source of truth. Check a task's title/content for a
different-project signal first (a distinct prefix, a reference to another repo's docs or
scripts); if found, the live-infra-check discipline from [[lango-3135-preauthored-premise-stale-live-infra-check]]
still applies, just pointed at the OTHER project's docs and machine state, including
re-verifying any predecessor task's own claimed scope rather than trusting it by title alone -
a stated blocker can be just as stale as the blocked task's own premise.

## Key relation

Sibling of [[lango-board64-preauthored-adr-descriptions-exceed-charcap]],
[[lango-3135-preauthored-premise-stale-live-infra-check]], and
[[lango-3147-adr-misread-hardened-host-gates-onboarding-not-just-enforcement]] - together these
now cover four distinct Lango-board-64 refinement traps: (1) char-cap overflow, (2) stale
infra-state premise within Lango's own repo, (3) ADR paraphrase drift, (4) a task that isn't
about Lango's own repo at all and needs a different repo's docs/live-state cross-checked.
