---
title: Codex Remote desktop-app pairing task is human-only, and the orchestration session may itself run on the flagged host
source: JengoWork task 2987, board 31 (Jengo Cloud Workspace)
type: pattern
date_integrated: 2026-09-09
tags: [human-only-task, infra-security, orchestration-host, needs-input, workspace-users-pattern]
relevance_to_jengo: agents dispatched to infra/pairing tasks must check whether the task's own warning describes the machine they are currently running on
---

# Codex Remote desktop-app pairing task is human-only, and the orchestration session may itself run on the flagged host

## Core Claims
1. A task asking to install a ChatGPT/Codex-style desktop app on a host and pair it to a
   personal phone via QR code cannot be completed end-to-end by an agent: it requires login
   with the human's personal consumer account (no vault credential is appropriate for this —
   it's not an API key, it's a personal login likely gated by 2FA) and a physical QR scan the
   task's own description explicitly attributes to the human ("fysieke actie the owner").
2. The Done-when criterion for this class of task is often itself a human action ("the owner
   starts a session from his phone"), not a system state an agent can bring about or verify —
   this is a stronger signal than the usual PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE (which
   gates the *start* of agent-doable work); here there is no agent-doable tail to gate.
3. Check whether the orchestration session is itself running on the exact host the task warns
   about, before treating the "which host" question as an abstract design choice: `hostname`
   + `ipconfig`/`ip addr` against the IP the task cites. Confirmed on task 2987: this session's
   own host resolved to the dev-VPS IP the task
   warned runs jengo-agi with its own credentials. Installing a remote-shell-granting tool
   under the SAME Windows user this orchestration session runs as would have given the owner's
   phone (and anyone who compromises that phone/account) full shell access to jengo-agi's own
   credentials — not a hypothetical, but the exact risk the task text already named.

## Key Concepts
- **Self-referential host risk**: an infra task can describe a security tradeoff about "the
  dev-VPS" in the abstract, while the agent evaluating it is a process running on that exact
  machine right now. The task text doesn't know this; the agent has to check.
- **Existing isolation pattern to point to, not necessarily execute unprompted**: jengo-cloud-workspace
  already has a working "workspace-users" lockdown pattern (provisioner + admin UI, see
  `jengo-cloud-workspace/docs/admin-user-management.md`) for creating isolated Windows accounts
  with `PasswordNeverExpires`, lockdown groups, `SeBatchLogonRight`. It's built for batch-logon
  Claude Code backend sessions, not necessarily an interactive GUI desktop app — worth citing as
  a concrete recommendation, but the mismatch (GUI needs an interactive/RDP session; the existing
  pattern targets batch logon) is itself a reason to ask before provisioning, not silently reuse it.

## Implications for Jengo
- Before creating any new privileged access surface (a new Windows user, a new remote-shell
  pairing) on a host that also runs production credentials (jengo-agi) or this very
  orchestration session, get human confirmation first — even when a cheap technical default
  exists — because the actor requesting confirmation and the actor at risk if wrong are not
  cleanly separable here.
- This is a specific instance of the CLAUDE.md "Human-Only-Actionable Tasks" split-ticket
  protocol: no PR-able remainder existed (nothing here is code), so the whole task routes to
  `needs input` + `HUMAN_ONLY:`, not `review`.

## Connections to Existing Knowledge
- CLAUDE.md § "Human-Only-Actionable Tasks" (the general protocol this task instantiates).
- `jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157.md` (same board/project, prior
  finding that this project's deploys are manual, not push-triggered — same theme of
  "infra state needs a human step the agent can name but not perform").

## Actionable Takeaways
- On any task proposing to install remote-access tooling or grant shell-equivalent access,
  run `hostname`/`ipconfig` and diff against any IP/hostname the task cites before making a
  host-choice recommendation — don't reason about "the dev-VPS" as an abstraction when it may
  be the ground the agent is standing on.
- When an existing lockdown pattern almost fits but was built for a different access mode
  (batch vs. interactive), say so explicitly in the recommendation rather than either forcing
  the mismatch or staying silent about it.
