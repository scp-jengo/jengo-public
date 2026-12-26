# Doc comment claimed connector routing; code bypassed it entirely (task 779, PR #711)

A controller method's XML doc comment can describe the *intended* architecture
rather than the actual call chain. Don't cite a doc comment as evidence a
write path reaches a particular backend — trace the real call chain with
grep, every time.

## What happened

Auditing `ShopifyConnector`/`MedusaConnector`/`PayloadCMSService` write paths
for velocity-guard coverage (seo-god, task 779/778 — a follow-up to task 312's
WordPress-focused `PUBLISH_ENTRYPOINTS_AUDIT.md`), a controller's FAQ-generation
method carries this doc comment:

> "Reuses FAQGeneratorService's existing platform-agnostic generation +
> publish methods (the "ToWordPress" in PublishFAQsToWordPressAsync's name is
> legacy — it delegates through IWebsiteConnector, so it routes to Medusa for
> Medusa-claimed sites)"

That's wrong. `FAQGeneratorService` injects `IWordPressSyncService` directly
in its constructor and has zero references to `IWebsiteConnector`/`connector`
anywhere in the file (confirmed via case-insensitive grep — zero matches).
For a Medusa product, `PushFaqsToWordPressAsync` is called with
`product.WordPressId.ToString()` as the external id — and Medusa-sourced
products always have `WordPressId = 0` (`MedusaService.MapToProduct`) — so
the call either POSTs to a nonsensical WordPress-plugin endpoint or fails.
It never reaches `MedusaConnector.PublishFaqAsync` → `MedusaService.
PublishFaqAsync`, the method that actually writes into the product's Medusa
metadata.

## Why this matters generically

A `IWebsiteConnector`/`WebsiteConnectorRouter` abstraction exists specifically
so callers don't need per-platform branches — but adoption is *partial*.
Some services (`PageAdvisorService`, `SprintService`, `ProductContentService`,
`AuditFixService`) were migrated to depend on `IWebsiteConnector`;
`FAQGeneratorService` was not, despite a controller comment asserting it was.
The comment likely described a planned/aspirational refactor, or was copied
from a sibling method, and nobody re-verified it once written.

**Generic lesson:** when a doc comment, PR description, or prior audit
asserts "X delegates through Y" or "this routes to Z," don't take it as
ground truth for what a write path actually reaches — especially when the
finding matters for something safety-relevant (here: which interception seam
a velocity guard needs to wrap). Grep the actual dependency the service
injects (constructor parameters) and follow the literal call, not the
comment's narrative.

## How this surfaced

Building the entry-point table for the audit, I traced every write method's
actual callers via `grep -rn` for the interface method name across the
codebase, rather than trusting either controller doc comments or the
`docs/PUBLISH_ENTRYPOINTS_AUDIT.md` Revision 2 branch's own "findings"
prose (which was accurate elsewhere, but doesn't mention this bug at all —
it was out of that revision's scope). Cross-referencing "what does the
constructor inject" against "what does the doc comment claim" is what
exposed the mismatch.

## Correction (2026-08-26, review of PR #711)

The "either POSTs to a nonsensical WordPress-plugin endpoint or fails" line
above is itself imprecise, caught during code review of the same PR before
merge. `FAQGeneratorService.cs:726` has a guard immediately before the push:
`if (product.WordPressId <= 0) { LogWarning(...); continue; }`. Since
Medusa-sourced products always have `WordPressId = 0`, this guard fires
every time — the call to `PushFaqsToWordPressAsync` is never even attempted.
The real behavior is a **silent no-op**: a warning log, `publishedCount`
stays 0, the controller still returns `200 OK` with the generated FAQs (they
were just never published anywhere). Confirmed no other code path in the
repo sets `WordPressId` on a Medusa-sourced `Product` (`grep -rn
"WordPressId"` across `SEOGod.Services`/`SEOGod.API`, only hit is
`MapToProduct`'s `WordPressId = 0`).

This also invalidates the audit PR's own remediation note ("if Seam 2 is
guarded, this entry point is already covered incidentally") — a guard on
`IWordPressSyncService` never sees this call either, since it's never made.

**Second-order lesson:** re-deriving a root-cause narrative by reading the
call chain top-down (controller → service → sync call) is not the same as
reading every guard clause along that chain. A conclusion can correctly
identify *that* a bug exists (this endpoint doesn't reach Medusa) while
being wrong about *how* it manifests (attempted-bad-POST vs. silent skip) —
and the "how" matters when the same paragraph is used to reason about
whether an existing guard elsewhere already covers the gap.

## Related

- [[stale-comment-claiming-shared-content-locates-missing-wiring]] — same
  family of bug (a comment describes behavior the code doesn't have), but
  that one is a *stale* comment (was once true, code changed underneath it);
  this one looks more like an *aspirational* comment (described intended
  design that was never actually built) — same fix, same detection method
  (grep the real call chain, don't trust the prose).
- The fix (route the controller through the connector abstraction instead) is a code
  change, out of scope for a read-only audit task.
