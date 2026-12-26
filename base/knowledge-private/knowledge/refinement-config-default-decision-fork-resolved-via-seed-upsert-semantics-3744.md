---
name: refinement-config-default-decision-fork-resolved-via-seed-upsert-semantics-3744
description: A branding/config-default change that TOUCHES a live-money field (M-Pesa commission recipient name) is not automatically a needs-input decision fork — check the seed/upsert semantics and whether the field is used in validation before escalating.
---

# Refinement: a "live-prod financial decision" fork can resolve via seed/upsert semantics, not always needs-input

Task 3744 (a client-ride / Maa Ride, JengoWork board 42): rebrand the whole app from "MAA RIDE"
to "MAALINK RIDE" — ~55 files, 135 occurrences. One of those occurrences was
`COMMISSION_RECIPIENT_NAME` (`apps/api/src/env.ts`), whose default value ("MAA RIDE") is shown
to drivers as the name they should see when they send M-Pesa commission payments — a real-world
fact tied to Safaricom's registration for that phone number/paybill, not something code can
decide. On its face this looked exactly like the "live-prod change whose correctness an agent
shouldn't decide alone" class of open decision the refinement skill says to route to `needs
input` with a Decision Proposal (see `refinement-decision-proposal-not-bare-diagnosis-1573.md`).

Before writing that Decision Proposal, two checks fully resolved it without the owner's input:

1. **Is the field used in any string-match validation, or just displayed?** Grepped
   `commissionService.ts` — `recipientOk` only compares `parsed.account`/`parsed.recipientPhone`
   against the configured paybill/account or M-Pesa number. The recipient *name* the driver sees
   is never compared against anything; it's pure display/instructional text. So a mismatch
   between the code's default and the real Safaricom-registered name can't break payment
   verification, only look visually odd to a driver.
2. **Does changing the code default touch an already-live database?** `prisma/seed.ts`:
   `prisma.appSetting.upsert({ where: { key }, update: {}, create: { key, value } })` — the
   `update` object is empty. Re-running seed on an already-seeded row is a no-op; it only ever
   sets the value on a brand-new database. A live deployment's admin-configured
   `commission.recipient_name` (independently editable via Admin → Commission Settings) is
   completely unaffected by the code-level default changing.

Together these downgrade the fork from "the owner must decide before implementation starts" to "a
technical note the implementer/admin should know" (Admin should also update the live setting
post-deploy for driver-facing consistency, but that's a manual follow-up, not a build blocker).
Task moved straight to `refined` with this stated in Technical notes, no `needs input` round-trip.

## Reuse

Before writing a Decision Proposal for a config-default fork that "smells" like a live-prod
money/identity decision, ask two questions first: (1) is the value used in any comparison/
validation, or only ever displayed/instructional? (2) does the seed/migration path that sets it
overwrite an already-existing row, or only fill a gap on first creation (`upsert` with an empty
`update`, `INSERT ... ON CONFLICT DO NOTHING`, a `findFirst`-then-`create` guard, etc.)? If the
answer to both is "no live effect, display-only, upsert never overwrites" — it's safe to make
the code change and note the real-world follow-up in Technical notes, not a `needs input` gate.

See `refinement-decision-proposal-not-bare-diagnosis-1573.md` (the sibling case where the fork
genuinely IS undecidable from code and needs the owner) for contrast.
