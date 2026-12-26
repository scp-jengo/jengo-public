# Task's own "How to review" naming a prior bug ID as a regression risk needs case-by-case tracing, not pattern-matching

Task 3046 (a client-platform, PR #1355) fixed a WordPress sync bug: `EnsureTypeMediaAsync`
returned `null` whenever a type's `ImageUrl` was blank, and the sync plugin treated `null`
featured_media as "delete the existing thumbnail" — wiping real thumbnails on every resync of a
type whose only photos live in its gallery (not a direct hero image). PR #1345's translation
backfill re-synced every translated type in one pass and hit this on every one, which is what
made `/racing-cars/` (and other category archive pages) show one shared stock photo per era
instead of each type's own photo.

The task's own "How to review" line named a specific historical fix as a regression risk:
"Confirm the change ... doesn't reintroduce the stale-thumbnail bug fixed under 869ehd33y." That
prior task added an `else { delete_post_thumbnail($post_id); }` branch specifically so a
genuinely-removed hero image (ImageUrl going from set to null, e.g. the last photo deleted in
Hazina) would clear WordPress's stale thumbnail instead of showing it forever.

PR #1355 removes that unconditional `else` branch entirely, replacing it with "only ever SET,
never delete." Read superficially, this looks exactly like reverting 869ehd33y wholesale — the
literal code shape (`delete_post_thumbnail()` call deleted) is identical to what would happen if
someone naively reverted that fix.

**The distinction that actually matters**: this task's own Done-when explicitly specifies the
new behavior for the "nothing anywhere" case — "A type with no ImageUrl and no gallery photos
keeps its existing thumbnail" — as a deliberate, bounded design decision (better a possibly-stale
real photo than a wiped/shared-stock one), not an oversight. Tracing the actual cases:

- Type has an ImageUrl → unchanged code path, unaffected.
- ImageUrl blank, gallery has photos → **NEW**: falls back to first gallery photo (by
  DisplayOrder), uploads/dedupes it, sets it as featured. This is the primary bug fix, and it
  actually makes 869ehd33y's original scenario work *better*: if a type's hero image is deleted
  but gallery photos remain, the thumbnail correctly updates to a real photo instead of going
  stale.
- ImageUrl blank, gallery also empty → returns `null` → PHP leaves the existing thumbnail alone.
  This is the ONE case where 869ehd33y's "always clear" behavior is genuinely narrowed to "never
  clear" — and it's exactly, literally, the case the task's own Done-when names as the desired
  behavior.

So the "regression" only reappears in the narrow sub-case that both the type's ImageUrl AND its
entire gallery are empty — and that sub-case is the one the task's own acceptance criteria
explicitly ask for, not an accidental casualty. The correct verdict is APPROVE with the tension
noted, not CHANGES REQUESTED for "reintroducing 869ehd33y."

**Generalization**: when a task's own "How to review" (or a prior review comment) names a
specific historical bug/task ID as a regression risk, the reviewer's job is not to check whether
the diff's code shape merely *resembles* an old bug — it's to enumerate the actual branches/cases
the new logic produces and check each one against (a) the old bug's original scenario and (b) this
task's own explicit Done-when items. A historical fix can be legitimately, deliberately narrowed
to exclude one sub-case by a later task, without that being a real regression — especially when
the later task's own spec says so in plain language. Grep for the named prior task's own commit
message/comment to recover exactly what scenario it was protecting against, then check whether
that specific scenario (not just "code that looks similar") is still covered.

Also confirmed in this review: `PostToSyncApiAsync`'s `JsonIgnoreCondition.WhenWritingNull` means
a `null` `FeaturedMedia` is omitted from the JSON body entirely (not serialized as `0` or literal
`null`), which is why the PHP-side `resolve_type_featured_media()` correctly treats "field absent"
as "nothing to report" rather than "explicit clear" — worth checking on any C#→PHP sync fix that
relies on distinguishing "value not sent" from "value sent as falsy" across the JSON boundary.

See also: [[a client-insights-modal-replacement-grep-selfmatch-and-css-token-scoping-2995]] (same
review-caution family — verify a claimed invariant against the actual code, not the surface
pattern) and the SYNC-ROUTE-SETS-BUT-NEVER-CLEARS / round-2-extension checks in the review
protocol (the pre-existing `featuredMediaId.HasValue || photoCount > 0 || action == "updated"`
guard at the follow-up-sync call site, unchanged by this PR, already implements that fix
correctly and was re-verified intact).
