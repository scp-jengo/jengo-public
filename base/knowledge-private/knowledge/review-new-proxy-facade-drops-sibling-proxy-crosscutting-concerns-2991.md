---
title: New remote-facade proxy path drops sibling proxy's routing + audit + policy hooks
source: JengoWork task 2991, PR #76 (<github-org>/jengo-cloud-workspace, ChatGPT MCP facade)
type: pattern
date_integrated: 2026-09-19
tags: [code-review, proxy, audit-trail, cross-cutting-concerns, mcp, jengo-cloud-workspace]
relevance_to_jengo: recurring review checklist item — applies to any repo where a new remote/API surface reuses an existing backend by re-implementing its own thin proxy layer rather than calling the existing proxy function
---

# New remote-facade proxy path drops sibling proxy's routing + audit + policy hooks

## Core Claims

1. When a router/gateway file has an EXISTING proxy function that forwards requests to a per-tenant backend, and a new PR adds a SECOND proxy path to the same backend for a new client type (a remote API, an MCP facade, a different auth scheme), the new path is a strong candidate to have silently dropped cross-cutting concerns the first path has, because it was written as new code reusing only the *destination* (the backend port/URL) rather than the *existing forwarding function*.
2. Two concrete cross-cutting concerns are easy to drop this way: (a) a routing/placement redirect that decides WHICH backend to actually hit for a given identity (here: `dedicatedUrlFor()`, sending a "dedicated" tenant to their own separate node instead of the shared local port), and (b) audit-log + policy-engine notification calls that fire only in the original proxy function, keyed off response status/method/path (here: `audit()` + `notifyLangoDecide()`, firing only on the browser-cookie proxy path's own `isCreate`/`isDelete` branch).
3. Both gaps are invisible to a green build/lint/test pass: the new facade's own tests exercise ITS OWN code path end-to-end (auth, tool dispatch, approval gating) and never assert that a sibling audit table row exists, or that a `dedicatedUrlFor`-placed tenant routed correctly — because nothing in the new test suite even constructs that tenant shape.
4. The finding is detected by literally reading the file's two proxy functions side by side and diffing what each one does around building the outbound request — not by chasing a specific bug report. In `jengo-cloud-workspace`'s `portal/router.js`, the browser-cookie proxy (around the `dedicatedUrlFor`/`isCreate`/`isDelete`/`audit`/`notifyLangoDecide` block) and the new `handleMcpRequest`'s `callBackend` sit ~300 lines apart in the same file.

## Key Concepts

- **Thin facade over an existing API** — a design goal stated explicitly in many of these PRs ("no new business logic, no parallel session model") is about NOT reimplementing backend logic; it says nothing about the PROXY/GATEWAY layer in front of that backend, which often quietly carries its own logic (placement redirects, audit, policy hooks) that a facade must still replicate to stay "thin" in the sense that matters.
- **Dedicated-tenant placement** — a tenant migrated off the shared node to their own machine (`tn.placement.mode === "dedicated"`) keeps a stale local port entry in `workspace-map.json` forever, because the registry regeneration (`regenMap()`) writes every active user's port unconditionally, with no awareness of placement mode. Any code path that does `lookup(email)` → `internalRequest(target.port, ...)` without first checking `dedicatedUrlFor()` silently talks to the wrong (stale/local) backend for a dedicated tenant.
- **Audit trail vs. policy engine notification** — two structurally similar but functionally distinct cross-cutting hooks that both live in the SAME proxy function, keyed off the same `isCreate`/`isDelete` detection: `audit()` is a compliance/observability log; `notifyLangoDecide()` is a fire-and-forget call to an external policy engine (Lango) whose own task explicitly claimed "every session start, all kinds, all proxied through the same POST /api/sessions path" gets notified — a claim a new proxy path silently falsifies.

## Key Relations

- A new client-auth scheme (Bearer API key for a remote MCP client) does NOT imply a new trust model needs new routing/audit logic from scratch — it should resolve identity, then delegate outbound request-building to the EXISTING proxy function (or a shared helper both call), not hand-roll a second `internalRequest` call.
- "No new business logic" (a PR's own stated design principle) is compatible with a genuine, in-scope correctness gap in the GATEWAY/PROXY plumbing that principle wasn't scoped to cover.

## Architecture / Mechanism

Generalized check: whenever a diff adds a new HTTP entry point in a gateway/router file that ultimately proxies to the same downstream backend(s) an EXISTING entry point already proxies to, grep that same file for every side effect the existing proxy performs around the outbound call (redirect/placement checks, audit calls, external notification calls, rate-limit/circuit-breaker state) and confirm the new entry point performs the same ones — either by calling the same shared function, or by explicitly duplicating the logic with a comment explaining why duplication was chosen over sharing.

## Implications for Jengo

- Add this as a review pass whenever reviewing a PR that adds a new "facade"/"connector"/"bridge" API surface (ChatGPT apps, webhook receivers, a second admin API) on top of an existing internal proxy — specifically check the EXISTING proxy function's full side-effect list, not just its destination resolution.
- Reinforces a theme already present in this review checklist under different names (PARALLEL-IMPLEMENTATION-PATH-UNGATED, SHARED-REVIEW-ENDPOINT-REUSE-DROPS-IMMEDIATE-APPLY): a new caller of an existing capability is a systematic place to look for a dropped cross-cutting concern, because the new caller's own author reasons about the NEW feature's happy path, not about every side effect the sibling caller silently depends on.

## Connections to Existing Knowledge

- `jengo-cloud-workspace-vault-approvalflow-reusable-approval-gate-pattern-1574.md` — same repo, an example of the RIGHT way to reuse a cross-cutting mechanism (this PR's own `lib/approval.js` extraction from `publish-runner.js` is a correct instance of this).
- `jengo-cloud-workspace-foundation-pr-manual-deploy.md` — same repo's general deploy/verification conventions.
- The review checklist's `PARALLEL-IMPLEMENTATION-PATH-UNGATED` and `SYSTEM-PROMPT INSTRUCTION COLLISION` checks are siblings in spirit: all three are "a second code path to the same effective outcome quietly diverges from the first."

## Actionable Takeaways

- When reviewing any new gateway/facade entry point, literally place it side-by-side with the sibling proxy function it most resembles and diff behavior, not just diff the code as text — git's line-based diff (and a green test suite) will not surface a missing side effect that the new code was never told to replicate.
- Fixed in this task by flagging CHANGES REQUESTED with the exact file:line pairs on both sides (router.js:150/167 vs 455-456, and router.js:167-168 vs 483-495) rather than approving-and-following-up, because both gaps affect the exact new capability (ChatGPT-triggered session start/stop) the task exists to ship, not an unrelated corner of the codebase.
