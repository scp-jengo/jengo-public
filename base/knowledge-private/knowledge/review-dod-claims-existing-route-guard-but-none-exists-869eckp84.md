---
title: A task's Done-when item can assert a pre-existing protection that never existed — verify, don't inherit
source: task 869eckp84 / PR #793 (a client Insights, a client-platform)
type: pattern
date_integrated: 2026-08-01
tags: [code-review, a client-platform, frontend-route-guards, authorization, review-protocol]
relevance_to_jengo: extends the existing review-protocol checklist (INHERITED-HUMAN-GATE-LABEL CHECK, DEFERRAL-TARGET CHECK, etc.) with a new failure mode — a Definition-of-Done bullet that describes existing system behavior ("still blocked", "existing guard unaffected") rather than new behavior the PR must build. That phrasing is a claim about the CURRENT codebase, not just a constraint on the diff, and needs the same falsification the review protocol already applies to PR-author claims.
---

# DoD item asserting pre-existing protection can be false — check it against the actual codebase, not just the diff

## Core Claims

1. A Definition-of-Done checklist item phrased as "X is still true / unaffected / unchanged" is implicitly asserting X was ALREADY true before this PR. That assertion can be wrong even when the PR itself does nothing wrong.
2. A reviewer who only checks "did the diff touch the thing this bullet warns about" (here: RequireRole.jsx, the Route definitions) can pass the PR while the underlying claim in the task's own prose is still false — because the diff genuinely didn't touch it, and never needed to for the assertion to already be broken.
3. This is orthogonal to whether the PR should be blocked: if the gap is (a) pre-existing, (b) not something the PR was asked to build, and (c) mitigated by a defense-in-depth layer (here, backend `[Authorize(Roles=...)]`), it is a flag-and-follow-up finding, not a CHANGES REQUESTED verdict.

## Key Concepts

- **Frontend route guard vs backend authorization**: in this repo, `RequireRole.jsx`'s own doc comment says it "complements the backend's `[Authorize(Roles = ...)]` checks" — it is explicitly a UX nicety, not the security boundary. A missing frontend guard is a *worse user experience* (an unauthorized user sees a page shell before its data calls 401/403), not necessarily a *data leak*, as long as the backend controller behind that page is itself correctly gated.
- **Narrow "How to review" scope**: this task's own author explicitly wrote "How to review: Menu filtering should reuse the existing role list/helper... The Changes backend filter must only restrict non-privileged roles" — two items, both of which PR #793 satisfied correctly and verifiably. The route-guard DoD bullet was defensive ("did this PR regress an existing protection"), not a third build target.

## Key Relations

- Task DoD bullet "existing route guard unaffected" implies a route guard already exists, which was false for a number of routes in the frontend route table, confirmed identical before and after this PR (the Routes block was untouched by the diff).
- Missing frontend guard + backend controllers that are role-gated at class level means the page shell renders for a low-privilege role but its data calls fail: annoying, not a leak.
- Missing frontend guard + a backend controller with only a bare class-level authorization attribute and sparse per-action role gates is a different risk level; that case was not fully mapped in this review and belongs in a dedicated audit.

## Architecture / Mechanism

`RequireRole.jsx`:
```jsx
export default function RequireRole({ allowed, children }) {
  const user = authStorage.getUser();
  if (!user || !allowed.includes(user.role)) {
    return <Navigate to="/" replace />;
  }
  return children;
}
```
It is opt-in per `<Route>` — there is no parent/layout-level wrapper enforcing it for a whole subtree, so every route that should be gated needs its own explicit `<RequireRole allowed={...}>` wrapper. Several routes never got one. This is a foot-gun: adding a new admin page is one `<Route path=... element={<Page/>} />` line away from being silently unguarded on the frontend, and nothing fails loudly when that happens (the backend may or may not save you, depending on that controller's own attribute).

## Implications for Jengo

- When reviewing a task whose DoD includes a "such-and-such is still blocked / unaffected" bullet about something the diff doesn't touch, don't treat "the diff didn't touch it" as satisfying the bullet. Spend the one grep/read needed to confirm the asserted pre-existing behavior is real (here: check the Route definitions for a `RequireRole` wrapper, or trace to the actual guard mechanism named in the task's technical notes).
- If the assertion turns out false but is (a) pre-existing, (b) out of the task's own explicit "How to review" scope, and (c) has a working defense-in-depth layer — this is the same shape as `ORTHOGONAL-DEFERRED-DECISION`: review and merge the PR on its actual scope, and name the finding in the consolidating comment as a follow-up recommendation, not a merge blocker.
- Before treating any such finding as low-severity, spot-check the backend authorization behind 2-3 of the unguarded pages (grep the controller's class-level and method-level authorization attributes): a bare class-level attribute with sparse per-action role gates is a meaningfully different risk level than a controller that is role-gated at class level, and that distinction should drive whether the follow-up is "nice to have" or "do this soon."

## Connections to Existing Knowledge

- Sibling review-protocol patterns already in the harness prompt: `INHERITED-HUMAN-GATE-LABEL CHECK` (don't inherit a stale caution label without re-testing it against real gates), `ORTHOGONAL-DEFERRED-DECISION CHECK` (a deferred decision the diff doesn't depend on isn't a merge gate), `DEFERRAL-TARGET CHECK` (a claimed deferral target's actual scope is a claim to verify). This pattern is the mirror image: not a *forward* deferral claim to verify, but a *backward* pre-existing-state claim embedded in the task's own DoD prose.
- See also `knowledge/review-verify-deferral-target-actually-covers-deferred-sites.md` for the general discipline of treating claims about scope/coverage as falsifiable rather than inherited.

## Actionable Takeaways

- Recommended (not executed this session, left as a comment): a follow-up task to wrap the unguarded routes in the role guard, and to audit controllers whose class-level authorization is weaker than their per-action gates.
- Generalize the review checklist: whenever a task's DoD contains a "not/still/unaffected" bullet, treat it as a claim about CURRENT (not just post-diff) system state and verify it the same way an ORTHOGONAL-DEFERRED-DECISION or DEFERRAL-TARGET claim would be verified.
