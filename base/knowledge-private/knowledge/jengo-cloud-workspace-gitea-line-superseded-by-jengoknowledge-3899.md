---
title: jengo-cloud-workspace's central-Gitea git-server line (1586/3899/3900) is superseded by JengoKnowledge - do not resume it
source: JengoWork task 3899 (board 31), review dispatch 2026-09-30; follow-up of jengo-cloud-workspace-gitea-deploy-3899-live-provisioner-lacks-code-and-no-backup-schedule.md
type: pattern
date_integrated: 2026-09-30
tags: [jengo-cloud-workspace, jengoknowledge, gitea, decision-resolution, needs-input, superseded]
relevance_to_jengo: a whole planned infrastructure line (deploy a Gitea server, wire it into the cloud-workspace provisioner) can be abandoned by a later, casually-phrased human decision without any task ever saying so explicitly - check the actual dependency chain (task 1586's own comments, sibling task status) before resuming or re-speccing any of it
---

# The cloud-workspace Gitea plan is dead; JengoKnowledge replaced it

## Core Claims

1. **Task 1586 (git-server + per-tenant knowledge repo) built and merged the Gitea integration
   (PR #83, <github-org>/jengo-cloud-workspace) but the server itself was never deployed.** Task
   3899 was the deploy step (Windows service, DNS, reverse proxy, backup, go-live). Its own
   Decision proposal comment got a clean "A" (hostname `git.example.com`) from the owner -
   then, days later, a separate comment said "we will do this using our own
   knowledge.a client project.com server", which reopened the whole approach. The final resolution
   (2026-09-29/30): "we hebben nu al een andere oplossing dus deze kan naar done?" - the owner had
   concluded the Gitea deploy plan is no longer needed at all.
2. **Live verification confirmed the abandonment, not just the question.** No `git.*` DNS record
   exists anywhere in the example.com zone; no Gitea NSSM service exists on the dev VPS
   (`<dev-server-ip>`, which IS this orchestration host); no `gitServer` block was ever added to
   `C:\jengo-portal\provisioner-config.json`. Meanwhile `knowledge.a client project.com` (IIS site
   `jengo-knowledge`, NSSM service `JengoKnowledge`, both live on this same host) is JengoKnowledge
   - a real, largely-shipped product (MCP tool server, per-project entity/relation graph storage,
   document/binary upload, ontology) that covers the same underlying need (a place for a tenant's
   knowledge to live) the Gitea-repo-per-workspace plan was built for.
3. **Sibling follow-up task 3900 (give Linux workspace nodes their own repo on the central git
   server) is independently parked in `someday`** - not `todo`, not `blocked` - which is
   consistent with the whole line being deprioritized rather than merely paused on one decision.
   Tasks 3901/3902 (core wrap-up git-push, admin UI git status) are already `done` - the CODE
   shipped even though the server it targets was never turned on; that code is now dead weight
   unless/until reactivated.
4. **No code anywhere wires jengo-cloud-workspace to JengoKnowledge.** `git grep -i knowledge` in
   the repo only turns up the git-repo-based `templates/knowledge-starter/` template and the
   git-provision/git-workspace PR #83 files - nothing MCP-related. So "JengoKnowledge replaces
   Gitea" is a decision about WHERE tenant knowledge should live, not a wiring that already
   exists; if a future task tries to make workspaces use JengoKnowledge instead of a git checkout,
   that is new integration work, not a flip-a-flag follow-up.

## Why this matters for Jengo

Before touching task 3899, 3900, or any new task that mentions "git server" / "Gitea" /
"knowledge repo" on the Jengo Cloud Workspace board, read task 1586's full comment thread first -
the Decision-proposal answer ("A") is NOT the final word; a later, easy-to-miss comment overrode
it. Don't resume the Gitea deploy runbook (`docs/git-server.md` in PR #83) on the strength of the
old "A" answer alone. Any future per-tenant-knowledge-storage task on this board should default to
routing through JengoKnowledge (MCP tool server, board 75) rather than reviving Gitea, unless a
NEW, explicit human decision says otherwise.

## Connections

- [[jengo-cloud-workspace-gitea-deploy-3899-live-provisioner-lacks-code-and-no-backup-schedule]] -
  the original refinement that scoped this exact deploy work, now moot
- [[jengo-cloud-workspace-node-git-wiring-secret-delivery-and-user-data-headroom-3900]] - the
  sibling node-wiring refinement, now parked in someday, consistent with this finding
- [[jengoknowledge-jk-platform-state-plus-board-n-list-id-convention-4398]] - what JengoKnowledge
  actually is and how shipped it already is
- [[decision-needed-triage-resolve-not-bounce-2945]] - the general "verify live, then execute"
  pattern this session followed: the owner's closing question was verified against live host state
  before acting, not bounced back for re-confirmation
