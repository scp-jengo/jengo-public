# Guard promoted from advisory to enforced: a rule that fails on the "never configured" default fails 100% for every tenant that never opted in (SEO God task 784)

**Date:** 2026-08-26
**Source:** JengoWork task 784 (board 5, SEO God) refinement; sibling task 780 / PR #721 (velocity guard enforcement, ADR 0014); new split-off task 786.
**Repo:** owner/seo-god, `backend/SEOGod.Services/Velocity/`

## What happened

Task 784 was filed by the 780 session as two "rule-policy / consolidation decisions, not wiring decisions", with the explicit recommendation to *monitor PublishGate HardFail/Override rates after PR #721 deploys before deciding* whether websites that never created a Sprint should be exempt from `SprintCapRule`.

Reading the code showed the question is not statistical at all - it is deterministic:

- `SprintCapRule.Evaluate` returns `Pass:false` ("No open sprint. Create a sprint before publishing.") whenever `ctx.ActiveSprint == null`.
- `Sprint` rows are created only by `SprintsController` (the Sprint Planner page, Step 15). Nothing auto-creates one. There is no "uses pSEO" flag on `Website`; `Website.Phase` defaults to `Foundation` for everyone, so it is not an opt-in signal either. The only signal is `Sprints.Any(s => s.WebsiteId == id)`.
- Client-side, `PrePublishGatePanel/state.ts::normalizePreflight` maps every failing preflight to a single `hard: true` gate, so every non-sprint website already sees "publish blocked" on every post in the editor and must type a 20-char override reason. That was tolerable only because it was bypassable and the editor has the override button.
- PR #721 (open, changes requested on 780) adds server-side `VelocityEnforcement.CheckAsync` at 5 entry points. Two consequences follow with certainty, not probability:
  1. `AutoPublishScheduledPostsJob` leaves a guard-blocked post `Scheduled` and retries next run ("no human present to override"). For a website with no sprint the rule fails on every run, so every scheduled post on every non-sprint website is deferred forever.
  2. `/api/wordpress-sync/article/{id}/publish` is called from `ArticlesPage.tsx` and `AIFindabilityPage.tsx`, neither of which mounts the preflight panel or its override button. Those buttons return 409 with no UI path to clear it.

So "monitor first" would have meant shipping a platform-wide stall of scheduled publishing and then reading it off the audit table.

## The pattern

When a guard/rule chain moves from **advisory** (client-side panel, `/preflight` endpoint someone has to call) to **enforced** (server-side 409, job skip), audit each rule for its behaviour on the *never-configured default state* of a tenant that never opted into the feature the rule belongs to. A rule whose unconfigured state is "fail" was invisible while advisory and becomes a 100%-deterministic block for every non-opted-in tenant the moment it is enforced - worst of all on unattended paths (scheduled jobs) and on UI paths that have no override affordance.

This is the same family as:
- `decorator-retrofit-requires-key-parameter-universal-across-write-paths.md` (task 780): a guard keyed on `BlogPostId` cannot wrap entry points that have no blog post.
- `scheduled-job-global-batch-count-crosses-tenant-boundary-780.md`: the same enforcing PR passed a platform-wide count into a per-tenant rule.
- `opt-in-wiring-gap-cluster` (memory): built-but-unwired features. This one is the inverse - wiring a feature in for tenants who never opted in.

## How to detect it during refinement

1. Ticket text says "monitor X after deploy before deciding" about a rule outcome -> ask whether the outcome depends on data (statistical) or on a default (deterministic). Grep the rule for its null/absent-state branch.
2. Find who creates the state the rule requires (`Sprint`, an API key, a config row). If only an opt-in UI creates it, every non-opted-in tenant is in the failing branch.
3. Trace the enforcing PR's call sites for (a) unattended jobs and (b) UI buttons without the override component. Either one turns "friction" into "stall".

## How it was resolved

- Task 784 refined as the exemption fix only (rule passes when the website has zero sprints; still hard-fails when it has sprints but none open) with `VelocityContext.HasAnySprint` as the one new field. Value 5 / Effort 2. Sequencing note posted on task 780: land 784 before or together with PR #721, do not deploy #721 alone.
- Item 2 (ship-batch consolidation onto `VelocityEnforcement.CheckAsync`, removing the duplicate `SprintServiceOptions`) split into task 786 with HARD PREDECESSOR 780 / PR #721. Two behaviour changes flagged for that PR: `BatchSizeRule` (max 10) newly applies to ship-batch, and the helper's 15-minute editor-override window applies too.

## Shipped

2026-08-26: PR #730 (fix/784-sprint-cap-no-sprint-exemption) implements the exemption exactly as
scoped above - `VelocityContext.HasAnySprint` set in `VelocityGuardService.BuildContextAsync` via
`_db.Sprints.AnyAsync(s => s.WebsiteId == websiteId)` (short-circuited when an open sprint was
already found, so no-open-sprint websites cost one extra `AnyAsync` at most). `SprintCapRule`
passes with a new "No sprint used yet" reason when `ActiveSprint == null && !HasAnySprint`, keeps
the old "No open sprint" hard-fail when `ActiveSprint == null && HasAnySprint` (closed-only), and
leaves the open-sprint cap/remaining branch untouched. Diff confined to 2 production files + 2 test
files as required by the ticket's own "How to review". Verified: build 0 errors; Velocity filter
127/127; full `SEOGod.Tests` 922/922 (0 pre-existing failures this run, vs. 1 noted in earlier
sessions - looks to have been fixed by an intervening PR); `SEOGod.Tests.Unit` 608/608. PR opened
ready-for-review, not yet merged - still must land before or together with PR #721 per the
sequencing note on task 780 (comment 2716).

## Ops footnote (same session)

A `python - <<'EOF' ... EOF` heredoc whose `assert` failed still let the *next newline-separated* command run, so a JengoWork task was created from the previous, over-length payload file. Chain payload-build and API-write with `&&` (or `set -e` inside a script file), never with a bare newline. Also: JengoWork `POST /api/v2/list/{id}/task` accepts `status` on create (landed at `refined`), and neither the create nor the `PUT` response echoes `value`/`effort` back, so those cannot be verified through the v2 surface.

Also: the deployed JengoWork server silently ignored `value`/`effort` on the v2 `PUT /api/v2/task/{id}` (response `err: null`, native `GET /api/tasks/{id}` still showed 3/3, tried combined with `status` and alone). `PATCH` is 405 everywhere and `PUT /api/items/{id}` demands the full item body (400, Title required). The skill's Phase-4 claim that the v2 layer accepts them does not hold on the current deploy - treat Value/Effort as best-effort and verify via `GET /api/tasks/{id}`.
