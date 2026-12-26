---
title: Context Registry wiring into Jengo AGI (task 4870) refined - no Assistant Gateway exists on this host, AGI half specced alone
source: JengoWork task 4870 (backlog refinement), jengo-agi Services/AgentCoordinator.cs
type: pattern
date_integrated: 2026-10-04
tags: [jengoknowledge, refinement, context-registry, jengo-agi, assistant-gateway]
relevance_to_jengo: implementer of 4870 and anyone asked about the Assistant Gateway
---

# Core Claims
1. Refined to value 13 / effort 8 / risk 30 / intent_confidence 50, hard predecessors 4866 + 4867 (both unbuilt on 2026-10-04).
2. Insertion point in jengo-agi: AgentCoordinator prepends the run-correlation block, then KnownProjectContextService.BuildContextBlock, to every prompt; EnforcePromptLimit truncates from the END, so the bootstrap goes right after the correlation block and must be size-capped.
3. AGI has no JengoKnowledge client; the key it uses must be user-owned (unowned km_ key -> no_user_context per 4866). Registry failure must fail open.
4. "Assistant Gateway" (named in 4866/4870) matches no repo, doc or code under C:\projects or in the knowledge notes. The gateway half was split out and the location asked of the owner in comment 19166.
5. Merging jengo-agi redeploys the live orchestrator: verify with an isolated harness, deploy only with the owner's go.

# Connections
[[jengoknowledge-context-registry-4866-refined-phase1-mcp-bridge-forces-project-slug]], [[jengoknowledge-context-registry-adapters-4867-refined-agi-map-global-jk-keeps-no-iam-orgs]]

# Correction 2026-10-08 (task 5122)

Claim 4 ("matches no repo, doc or code") is wrong: the gateway is <github-org>/jengo-assistant-gateway (private, develop). The local-disk search missed it because the repo is not cloned on this host. See [[jengo-assistant-gateway-5122-repo-exists-skeleton-agi-link-cannot-work]].
