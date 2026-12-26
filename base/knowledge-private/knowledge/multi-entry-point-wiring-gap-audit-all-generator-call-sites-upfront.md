# Multi-entry-point wiring gap: audit every caller of the extension point up front, not just task-named files

**Context:** SEO God task 566 (PageAssemblyOrchestrator, PR #671). The task asked for a
post-generation pass (FAQ/meta/schema/image/external-links) to run automatically "when an
article is generated." The codebase has 5 distinct call sites that generate a full
`BlogPost` via `IBlogPostGenerator.GeneratePostAsync(...)`: `BlogController`'s single-generate,
idea-approve, and generate-from-plan (bulk); `AIContentController.GenerateFromBrief`; and
`CompetitorsController.CreatePostFromContentGap`. The task description's own "Files to Check"
list named only `BlogPostGeneratorService.cs` and the four side-generator services — it never
enumerated the *callers*.

**What happened:** round 1 wired the 3 `BlogController` call sites (correctly matching the
task's named files) and shipped. Round 2's review found `AIContentController.GenerateFromBrief`
was also a real, reachable generation entry point (wired from `ContentBriefEditor.tsx`) that
got none of the assembly pass. Round 3's review found a *third* — `CompetitorsController.
CreatePostFromContentGap` — same bug, same fix. Three separate review rounds each found one
more missed call site, instead of one implementation pass covering all of them.

**Why it recurred:** each round's fix was scoped to "the file the reviewer just named," not
"every implementer of the pattern the reviewer's finding implies." The task description biased
the first pass toward its own named files; the actual complete set of affected call sites was
never enumerated by grep until forced to by repeated review rounds.

**How to apply:** when a task asks to hook new behavior onto "generation completing" (or any
cross-cutting completion/lifecycle event) for a service with an interface (`IBlogPostGenerator`,
`IPageGenerator`, etc.), grep every call site of that interface's completion method *before*
writing the fix, not just the ones the task description names:
```
grep -rn "GeneratePostAsync(" backend --include=*.cs
```
Categorize each hit: does it produce a full user-facing post the new pass should cover, or is
it an unrelated internal/test/idea-stub call that legitimately stays out of scope? Wire (or
explicitly document as out-of-scope, with a one-line reason) every hit in the *first* PR. This
converts "review keeps finding one more" into "reviewer confirms the audit was complete,"
which is a materially different, much shorter review cycle.

See also [[a client-change-create-new-entitytype-opt-in-wiring-gap]] and
[[stale-comment-claiming-shared-content-locates-missing-wiring]] — the same generalized
pattern (a shared capability that must be threaded through every caller, not just the one a
task names) recurring across a third, unrelated codebase.

Unrelated to the wiring gap itself, this round also hit the merge hazard
[[merge-conflict-sibling-constructor-widen-breaks-concurrent-test-552]] documents: task 565's
BYOK work widened `OpenAIService`'s constructor on `develop`; this branch's own
`ExternalAuthorityLinkServiceTests.cs` (predating that merge) broke the same way task 552's
`BrandEntityAuditServiceTests.cs` did — a third same-day occurrence of the pattern.
