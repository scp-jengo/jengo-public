---
title: AI-Programmeerteam client board reuses TaskManager, whose SSO is internal-only
source: ClickUp task 869efuk6t (backlog refinement, 2026-08-09)
type: pattern
date_integrated: 2026-08-09
tags: [clickup-refinement, taskmanager, sso, client-facing, product-launch, needs-input-gate]
relevance_to_jengo: first client-facing (external paying customer) product ticket seen in refinement so far; the reuse plan it proposes has a structural gap future AI-Programmeerteam sub-tasks will hit again
---

# AI-Programmeerteam client board reuses TaskManager, whose SSO is internal-only

## Core Claims
1. Task 869efuk6t proposed reusing TaskManager (`C:\projects\taskmanager`, not `E:\projects\taskmanager` as the ticket text said — path is machine-specific and was stale/wrong) as a per-client customer-facing task board with "per klant een eigen board + SSO-account".
2. TaskManager's actual auth (per its own README) is OIDC/PKCE against the company's own IAM — the owner's **internal** company IAM, meant for internal team members, with users auto-provisioned from IAM on first login. There is no separate customer-facing identity system.
3. The task-intake API the ticket also wants reused (referred to in the ticket as "jengo-system-private #17, fail-closed") is real: `jengo-agi/Services/TaskIntakeService.cs`, `POST /api/intake/task`, confirmed fail-closed (disabled or no ApiKey configured -> 503). It lives in jengo-agi, not jengo-system-private — the ticket's repo attribution was off, but the mechanism itself checked out.
4. No onepager PDF (`sales/ai-programmeerteam-onepager-2026-08.pdf`) exists anywhere in `jengo-knowledge-private`, nor as a ClickUp attachment on the task. The pricing figures cited in the ticket body itself were usable directly, so this didn't block refinement, but a future agent citing "see the onepager" for anything not already in the ticket text will hit a dead end.

## Key Concepts
- **Internal-tool-reused-as-external-product gap**: an internal tool's auth boundary (here: TaskManager's IAM-backed SSO) is scoped to internal team members. Reusing the tool's *features* (boards, drag-drop, attachments) for external paying customers does not automatically make its *auth* customer-safe — mixing external client identities into an internal IAM, or exposing internal IAM login to clients, is itself a security/architecture decision, not an implementation detail.

## Key Relations
- Reuse-not-rebuild instinct (correct, per the ticket's own "hergebruik, geen nieuwbouw") can silently carry over a component's auth model along with its features — the two need to be evaluated separately.
- A ticket's own explicit line ("Eerst scope-review door the owner voor dit naar todo gaat") is itself the PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE signal — no need to independently discover the need for one; take the ticket at its word and route to `needs input` rather than `refined`.

## Implications for Jengo
- When refining any future AI-Programmeerteam sub-tasks (this is a product-launch epic that will very likely spawn several more tickets), do not assume TaskManager's SSO is client-ready — the identity-system decision from 869efuk6t's `needs input` comment must be resolved first, and later tickets should reference that resolution rather than re-raising the same open question.
- General pattern for any "internal tool -> external customer-facing product" ticket: check the reused tool's auth/identity backing explicitly, not just its feature set, before treating "reuse it" as settled.

## Connections to Existing Knowledge
- Related to the existing `todo-task-own-dod-requires-pre-implementation-human-goahead.md` gate pattern (same family, one refinement stage earlier, per this session's orchestration instructions).
- Related to `dual-vault-desync-prod-credential-rotation-not-propagated.md` in spirit: another case where a system boundary (there: two vaults; here: internal vs. external identity) look unified but aren't, and treating them as one silently propagates risk.

## Actionable Takeaways
- Future refinement/implementation of AI-Programmeerteam sub-tasks: check ClickUp for the resolution of task 869efuk6t's two open questions (client identity system, execution-machine choice) before treating TaskManager SSO or a specific host as settled.
- Skill authors: consider adding "check the reused component's auth boundary, not just its features" as an explicit sub-step under the existing reuse-scan guidance in `clickup-refinement.md`, if this pattern recurs on a second AI-Programmeerteam-tagged ticket.
