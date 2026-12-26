# SEO God: "Approval failed" generic error — sibling controller action already has the right pattern

**Task:** JengoWork board 5 (SEO God), task 1173, 2026-09-02.

## The pattern

A bug ticket ("click Approve, get a generic 'approval failed'") traced to a **catch-all
exception handler in one controller action that discards the real exception**, while a
**sibling action in the exact same file** already does it correctly — catches a specific
exception type and returns `ex.Message` to the caller. This is a new member of the
clickup-refinement.md "done more than the ticket assumes" pitfall family (#16-#40), but
specific to **error-surfacing asymmetry** rather than a missing feature/data/wiring gap.

Concretely: `BlogController.ApproveIdea` (`BlogController.cs:395-449`) has a blanket
`catch (Exception ex)` that always returns the same string ("Failed to generate full blog
post") regardless of cause. Forty lines above it, `GenerateIdeas` (`:380-389`) already
catches `InvalidOperationException` specifically and returns `ex.Message` — the exact
pattern `ApproveIdea` needs, sitting in the same file, clearly never applied to the newer
action.

**Detection heuristic for future refinement passes:** when a bug ticket's symptom is "generic
error message, no detail," don't just spec "add more specific error handling" in the
abstract — grep sibling actions in the SAME controller/service for an existing
try/catch-with-specific-exception-and-message pattern first. If one exists, name it as the
template in Technical notes (file:line) rather than inventing new error-handling shape from
scratch. This is cheaper to review (mirrors known-good code) and avoids two different error
conventions living in the same file.

## The compounding frontend layer

Even a correctly-detailed backend error is worthless if the frontend throws it away. Four
separate React pages called the identical `POST /api/blog/{postId}/approve` endpoint:

- `AIFindabilityPage.tsx:206-219` and `BlogPage.tsx:213-227` — hardcode
  `alert('Failed to approve idea')` on ANY catch, discarding the response body entirely.
- `AIBlogsPage.tsx:209-223` and `BlogEditPage.tsx:236-256` — already read
  `err.response?.data?.error` and show it.

Same lesson as the backend: two of four call sites already do it right. The fix is "mirror
the other two pages," not "invent a new error-display mechanism."

## Why this shared-endpoint structure matters for scoping

Because all four frontend pages hit the SAME backend endpoint, this is confirmed to be a
**single shared root cause**, not independent bugs per page (see
`refinement-shared-endpoint-duplicate-bug-no-title-overlap.md` for the general "check for
shared endpoints before treating symptoms as separate" instruction — this task is a clean
positive instance of that check, not a correction to it).

## Cross-reference

Related family members in `clickup-refinement.md`: #16 (deploy-drift), #17 (data no-op),
#20 (orphaned FE), #35 (BE ships ahead of ticket) — all "done more than assumed" reframes
for feature/data gaps. This is the first documented instance for **error-message quality**
specifically. Worth watching for a second occurrence before promoting to a numbered pitfall
in the skill file itself.
