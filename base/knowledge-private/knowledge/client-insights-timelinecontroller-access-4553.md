---
title: A class-level authorize attribute overridden per action - audit the whole controller, not the one finding
source: Task 4553 (JengoWork board 2, a client Insights), security-scan intake finding
type: discovery
date_integrated: 2026-09-29
tags: [security, authorization, extraction-pipeline, audit-pattern]
relevance_to_jengo: security scans surface one endpoint at a time; the structural pattern predicts further findings on the same controller.
---

# Class-level authorize attribute overridden back to anonymous on most actions

## Core Claims

1. A controller can carry a class-level `[Authorize]` and still override it back to `[AllowAnonymous]` on most actions. The class attribute alone says nothing about the real gate map.
2. Typically only the highest-consequence bulk-mutation actions stay gated (admin-only approve/reject of queued changes), while single-record write actions are left open.
3. A security scan named one write action (editing a change's proposed data) while only admins could approve or reject it, so an attacker could plant data that a trusting human later approves. The fix was the same shape each time: add an admin role requirement; the frontend already sent a bearer token, so the legitimate UI flow was unaffected.
4. A second finding on the same controller in the same batch confirmed the prediction. New wrinkle: the action was not hidden from non-admin logged-in users client-side, so the fix changes real behavior for authenticated non-admin users, not only anonymous callers. Flagged as a small UX follow-up (hide the button), not a blocker.

## Key Concepts

- **Class-level authorize overridden by action-level anonymous is easy to audit wrong.** A grep for both attributes across the whole controller is the fast way to see the real gate map.
- Pair every "who can propose/edit" endpoint with "who can approve": an unauthenticated edit step in front of an authenticated approval step defeats the approval.

## Implications for Jengo

- Future scans will likely surface more findings on the same controller, one endpoint at a time. When refining one, grep the whole file for the authorize/anonymous pattern first rather than treating each finding as isolated.
- Scope each refinement to the one endpoint the scan named, but note the broader pattern in the technical notes so a reviewer sees the shape of the problem.
- A dedicated audit ticket for every write endpoint on such a controller is more efficient than N one-off tickets; creating it is a human or future-scan decision.

## Actionable Takeaways

- Before fixing a single anonymous-override finding on any controller, grep the whole file for the same attribute pair; keep the fix narrow but name what else was found so the pattern is not rediscovered from scratch on the next scan pass.
- Related scan-batch finding: [[a client-insights-prtest-runner-account-4554]].
