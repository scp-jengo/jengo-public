---
title: A new admin-only report endpoint had only frontend role gating, no backend role attribute, despite in-repo precedents for exactly this pattern
source: task 869em25h9 (a client Insights, Missing-Translations list), PR #1137, 2026-08-19
type: pattern
date_integrated: 2026-08-19
tags: [a client-platform, authorization, review-checklist, rbac, code-review]
relevance_to_jengo: adds a simple, high-recurrence item to the review checklist family for a client-platform. It concerns a read/report endpoint rather than a mutation, and the gap is trivially fixable but easy to miss because the frontend gating looks complete on its own.
---

# New admin-only report endpoint: frontend gate present, backend role gate absent

## Core Claims

1. A PR added a read-only curator report endpoint, explicitly modelled on an existing Admin-only
   "Generate completeness report" feature.
2. The frontend correctly gated the new page and button to the Admin role (route wrapper plus a
   conditional around the toolbar button).
3. The backend endpoint had no role check of its own: only the controller's class-level bare
   authorization applied. In principle any authenticated non-Admin role could call it directly,
   bypassing the frontend gate entirely.
4. This was a deviation from an established in-repo pattern, not a stretch interpretation: the
   sibling report controller is role-gated at class level, and an equivalent report/scan action in
   the same controller was individually role-gated. The new endpoint deviated from both without
   acknowledgment. The finding was raised in review as a one-line fix.

## Key Concepts

- **Frontend RBAC is not backend RBAC.** A role wrapper in the router or a conditional around a
  button only hides the UI affordance; it does nothing to the HTTP endpoint itself. This is easy to
  miss on a report/read endpoint (as opposed to a mutation) because the review instinct for "is this
  dangerous" skews toward write paths, and the codebase's own role-gated endpoints skew the same way.
- **In-repo precedent is the cheapest way to catch this.** Rather than reasoning abstractly about
  whether a report endpoint should be gated, look at the same controller (and any sibling controller
  the task names) for an existing endpoint doing the same kind of thing. If one exists and is
  role-gated, the new one's missing gate is a concrete, evidenced finding, not a stylistic nitpick.

## Key Relations

- A lightweight sibling to the larger review-checklist items about authorization boundaries that are
  present somewhere in the system but bypassed by one specific path. This case is simpler: the
  boundary was never present on the backend at all, only in the frontend router.

## Implications for Jengo

- When reviewing any new Admin-only feature in a codebase with a frontend/backend split, always
  check for the backend role attribute on the specific new endpoint. Do not accept "the frontend
  correctly hides it" as proof the feature is Admin-only. Compare against already-gated sibling
  endpoints in the same controller as a quick precedent check.
- The fix is always a one-liner, so it is a cheap, low-risk finding to flag every time rather than
  letting it slide as low severity.

## Actionable Takeaways

- For any PR adding an Admin-only page or report, check the target controller for its own existing
  role-gated read endpoints before approving: the presence or absence of a matching pattern in the
  same file is a fast, concrete tell.
