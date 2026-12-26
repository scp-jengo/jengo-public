---
title: jengo-cloud-workspace — an "OPEN, needs the owner" provider-choice backlog item can collapse once you read docs/ first
source: JengoWork task 3494 (Dedicated tenant-machine op Windows), refinement session, 2026-09-19
type: pattern
date_integrated: 2026-09-19
tags: [jengo-cloud-workspace, refinement, mode-1-adopt, decision-proposal, provisioner]
relevance_to_jengo: repo-specific but the method (read docs/ before drafting a decision fork)
  generalizes to any repo whose architecture decisions are written down as standing docs rather
  than only living in code
---

# jengo-cloud-workspace: dedicated Windows tenant task already had most of its answer in docs/

## Core Claims

1. Task 3494 arrived in `backlog` with `value`/`effort`/`intent_confidence` already non-null but
   zero comments and the raw, un-refined original description still in place — not a clean
   auto-advance-blocked case (the description itself had never been rewritten), just an
   incompletely-worked prior pass.
2. The task's own text posed an "OPEN, decision the owner" fork between three ways to get a tenant
   a dedicated Windows machine: (a) a new cloud-API driver (IONOS/Azure/AWS), (b) the cloud provider
   dedicated/Robot with a hand-installed Windows image, (c) "adopt-mode" (manual/semi-automatic
   VM + `install_remote.py` + `setup.ps1`). Reading `docs/install-modes.md` and
   `docs/dev-vps-mode1.md` before drafting anything showed option (c) is not a proposal — it is
   **already built, and already proven live** for this exact dev-VPS's own workspace
   (`provisioner.py attach --os windows`, `ByoDriver`, live since 2026-09-02).
3. `docs/node-dns-iam.md` (task #3421/#3422) showed the DNS+TLS+IAM-redirect-URI automation that
   makes a dedicated node reachable and gated is currently wired ONLY to the the cloud provider/Linux `create`
   path (bash + caddy + `node-gate.js`) — an attach/Windows node has no equivalent yet. That is the
   one genuinely open, unbuilt piece; every option (a/b/c) needs it built from scratch, since none
   of the Linux automation carries over to IIS/PowerShell.
4. `portal/router.js`'s dedicated-placement redirect (task #3420, `tn.placement.mode ===
   "dedicated"`) is already OS-agnostic — it just reads a URL out of `tenants.json`. The task
   description's own "router-redirect naar de node blijft" concern was already true before this
   session started; no new work was needed there.

## Implications for Jengo

- **Before writing a Decision-proposal fork for ANY repo that has its own `docs/` directory,
  read the docs whose filenames match the fork's own keywords (provider, install mode, IAM, DNS)
  first.** A fork framed as genuinely open in a task's prose can already be half- or
  fully-resolved by a standing architecture doc that the task's author (a backlog-seeding process,
  or an earlier version of the owner's own wish) never cross-referenced. Skipping this risks
  presenting the owner with a full A/B/C choice when the honest answer is "C already exists, here is
  the one real remaining gap."
- This generalizes beyond this repo: any repo with a `docs/` folder recording past architecture
  decisions (ADR-style or not) should have that folder searched before a refinement session
  concludes a technical fork needs a bare human decision. It does not replace the
  needs-input/Decision-proposal mechanism itself (per
  `jengo-knowledge-private/knowledge/refinement-decision-proposal-not-bare-diagnosis-1573.md`) —
  it changes what the proposal's recommendation is grounded in, and can shrink an apparent 3-way
  provider fork down to "which provider creates the VM" (an operational choice with no
  architecture consequence) plus one concrete remaining engineering gap.

## Connections to Existing Knowledge

- [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] — same repo, PR/deploy
  conventions (this session didn't touch code, so didn't need them, but any follow-up PR
  implementing the Windows DNS/TLS/IAM gap will).
- [[jengo-cloud-workspace-scoped-repo-cloning-plus-scratch-provisioner-verify-3297]] — same repo,
  how to verify `provisioner.js`/`provisioner.py`-class changes without touching live tenant
  state; the future implementation task for the Windows automation gap should reuse this.
- `jengo-knowledge-private/knowledge/refinement-decision-proposal-not-bare-diagnosis-1573.md` —
  the standing rule this session followed (never bounce to needs input with a bare question).
