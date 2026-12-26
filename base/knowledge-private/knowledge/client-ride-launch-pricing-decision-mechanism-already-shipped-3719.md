---
name: a client-ride-launch-pricing-decision-mechanism-already-shipped-3719
description: NarokRide task 3719 (define launch pricing strategy) looked like a business-only ask but the execution mechanism (admin-adjustable commission + promo codes) was already fully built - refinement should verify this before assuming a business-strategy task implies future code work
metadata:
  type: project
---

Task 3719 ("NarokRide: define launch strategy - offer free or at low cost initially
to attract first drivers and users") arrived on JengoWork board 6 (Jengo Live Meeting's
"Meeting Agent" list - tasks auto-extracted from meeting transcripts, not always
software-shaped) with an empty description and no comments.

**Why: this is a distinct sub-case of the existing "genuine business decision ->
Decision proposal -> needs input" pattern** (see the refinement skill's own
DECISION PROPOSAL section, and `refinement-decision-proposal-not-bare-diagnosis-1573.md`).
The distinguishing fact worth separately recording: a task can look like it implies
future code work ("offer free or at low cost") when the codebase already ships the
full mechanism to execute either option with zero new code. Reading
`packages/config/src/index.ts` (a default commission rate, "once seeded, the admin
dashboard is the source of truth") plus `apps/admin/src/app/(dash)/pricing/page.tsx`
(per-category commissionRate 0-50%, audit-logged) and `.../promotions/page.tsx`
(admin-managed promo codes, already wired to a real `PromoCode`/`PromoCodeUsage`
Prisma schema) showed the only real gap is a DECISION (which commission rate, which
promo terms, how long), not an implementation gap.

**How to apply:** Before drafting a Done-when for any "decide/define strategy X"
ticket, grep the actual codebase for whether the mechanism to execute the decision
already exists (an admin screen, a config flag, an existing CRUD endpoint) rather
than assuming a spec needs to describe new code. If it already exists: effort is
tiny (applying the decided numbers through an existing UI), value is often still
real code changes remain, price the effort field accordingly do not default it to a
size that assumes a build is still needed. Write the Decision proposal fork as
normal (see `refinement-decision-proposal-not-bare-diagnosis-1573.md`) and name the
already-shipped mechanism explicitly in Technical notes so the option chosen by
the owner can be applied same-session with no further dev work once he answers.

See also: `jengowork-lango-board64-preseeded-backlog-verify-trim-advance-3150.md`
(a different reason a backlog task can arrive already largely resolved) and
`refinement-decision-proposal-not-bare-diagnosis-1573.md` (the Decision proposal
mechanics this task followed).
