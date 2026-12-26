---
title: Agent-architecture ADR 4142 - a parallel session's finished draft described the wrong agents; what the epic actually needs
source: task 4142 (board 1, Jengo AGI), PR <github-org>/jengo-agi#282, 2026-10-17
type: pattern
date_integrated: 2026-10-17
tags: [jengo-agi, adr, agent-architecture, epic-4142-4153, concurrent-dispatch, 4980, jengoknowledge, migration]
relevance_to_jengo: the next refinements and builds of 4143-4153 start from this ADR; a repeat of the wrong-agents reading or the JengoKnowledge-as-repo-store reading would send them the wrong way.
---

# What happened

A second session on task 4142 opened PR #282 (an ADR, status "Accepted") and moved the task to review about ten minutes before my own session finished. My Step 0 had read zero comments and no PR; the other session landed meanwhile (my own push was rejected, which is how I found out). I did not open a second PR. I checked the draft against ground truth, found real defects, and rewrote the ADR on the same branch (commit c513d94), updated the PR body, and posted one comment.

# Defects found in the parallel draft (all checkable)

- It took AGI service classes (`SeoVisibilityAgentService`, `AutonomousAgentService`, `CyclingResolverService`) and the worktree pool slots (`worker-agents/agent-001..`, listed in `agent-network/worktree-agents.json`, disposable per 4980 section 6.4; the `E:\projects\worker-agents\agent-001..006, seat-01` path does not exist) for the agents. The epic's subject is the persona agents with the five-repo layout: Jengo (56 `jengo-*` tier repos) and a client (16 repos under `a client project`).
- "(inferred)" meanings for #1586, #3623, #3933, #4005 were all wrong: Gitea knowledge repo per workspace, workspace-core provisioner clone/detach flow, JengoKnowledge architecture, JengoKnowledge Git endpoint.
- It chose JengoKnowledge for `knowledge/`. The Git endpoint (`jengo-knowledge/docs/git-interface.md`) is a materialized view: only `refs/heads/main`, only flat text under `files/`, no subdirectories, no binaries, no symlinks or submodules, no force push. It cannot hold an agent repo tree or its history.
- It did not know the approved 4980 standard (the owner, 2026-10-10) and put `billing-mode` and `allowed-providers` into a git-tracked `identity/` module, which would let repo content steer which subscription runs (ExecutionGuard hard rule).
- "Accepted" with no approval; "no open questions for #4143" without defining override semantics.

# What the epic needs (decisions in docs/adr-one-repo-per-agent.md, status Proposed)

- Agent = persona (4980 D2). One repo `agent-<slug>`; modules are directories; `registry/` holds definitions, runtime state goes to untracked `.state/`.
- Overlay base -> business -> agent -> instance = the 4980 scope ladder public/tenant/person/device; profile `layer/` (pinned, read-only) plus `seed/` (copied once), the approved JCW core/workspace pattern generalized. Locked safety rules; manifest classes shared/tenant/instance/secret-ref.
- Tenant data via mounts (4980 client kit repos are the mount sources). Jengo's `knowledge` stays a whole-module mount until 4989 and 5365.
- Storage: Git on GitHub (4981 option A); JengoKnowledge as a mount.
- The 4149 `AgentDeployManifest` (merged before this ADR) is the instance record, not the agent manifest.
- Migration gates: ADR approval, 5365 (live line per tier, needs input), 5368/5364 (credential clean-up of tier-repo history), backup, the owner signs the pilot. Rehearse on a local mirror of a client first; it is client-owned, so nothing is written to the client's org.
- Subtree merge keeps SHAs, authors and dates and supports a later delta (`git merge -X subtree=<dir>/`); tried on scratch repos on 2026-10-17.
- Six items need the owner's yes/no (C1-C6); the biggest is that the ADR replaces 4980 D1 for an agent's own modules.

# Reusable lessons

1. A fresh concurrent session's PR can be healthy mechanically and wrong in substance. After the CI/mergeable check, verify the document's claims against the code, the disk and the board. "(inferred)" in a design doc means a guess; GET every task number you cite.
2. A decision ticket written before a related standard (4142 was created 2026-09-24, 4980 approved 2026-10-10) can contradict it. Search `knowledge/` for the standard before designing; the ticket's technical notes will not mention it.
3. "Agent" has at least eight meanings in this code base (persona, service class, worktree slot, task role, role spec, provider identity, developer identity, workspace agent). Pin the meaning with the approved standard before inventorying.
4. The Bash tool halves backslashes in quoted heredocs: a regex with `\\` failed; write scripts with the Write tool.
5. Check a candidate store's documented limits before choosing it (here one doc page decided the storage question).

# Links

[[modular-agent-architecture]] [[jengo-repo-structure-standard-4980]] [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]] [[tier-repo-consolidation-closing-audit-secret-scan-must-cover-service-token-formats-5353]]
