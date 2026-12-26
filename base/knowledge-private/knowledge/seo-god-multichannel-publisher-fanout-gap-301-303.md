# SEO God IMultiChannelPublisher fan-out gap (tasks 301/303): audit every status-assignment site, then triage sync-vs-actual-publish

**Context:** SEO God tasks 301 (Step 13, Newsletter/Mailchimp publisher, PR #488) and 303
(Step 11, MultiChannelPublisher + LinkedIn, PR #491) both shipped in May 2026 and both went
through 5-6 "already at review, no action" re-queue diagnoses before merging — but nobody
ever exercised the actual fan-out in production. Live-prod QA on 2026-08-26 found the real
gap on both tickets simultaneously: `IMultiChannelPublisher` was registered in DI
(`Program.cs`) since day one, but nothing in the app ever called `PublishAsync` on it. A
prior session (worktree `seo-god-301`, abandoned mid-session ~5.5h earlier) had already found
and fixed 2 of 5 real call sites before being interrupted; this session found and fixed the
remaining 3 by generalizing the audit. Shipped as PR #713.

**Confirms the generalized pattern** in
[[multi-entry-point-wiring-gap-audit-all-generator-call-sites-upfront]] and
[[a client-change-create-new-entitytype-opt-in-wiring-gap]] in a fourth, unrelated codebase: a
shared cross-cutting capability behind an interface gets wired into the ONE call site the
implementer had in mind, and every other real caller silently misses it until someone greps.

**The audit, concretely:** `grep -rn "PostStatus.Published" backend --include=*.cs` surfaced
~15 hits. The 5 real "publish this post right now" actions:
- `BlogController.PublishPost` (`/publish`, WordPress target)
- `BlogController.PublishToPayload` (`/publish-payload`, Payload CMS target — only when
  `status == "published"`, not the default "draft")
- `AutoPublishScheduledPostsJob` (scheduled auto-publish — the exact unattended path
  Newsletter `AutoSend` exists for)
- `BulkOperationsService.PublishAsync` (bulk-publish action)
- `SprintService.PublishOneAsync` (pSEO Velocity sprint batch ship — the umbrella feature
  this whole 18-step integration plan serves, and the single highest-volume call site)

**The new nuance this occurrence adds — NOT every `PostStatus.Published` write is a fan-out
site:** `WordPressSyncService`, `WordPressImportService`, and `UrlsController`'s CMS-sync
mappers also set `PostStatus.Published`, but they were deliberately left unwired. Those mirror
a post that is already published on an EXTERNAL system (a WordPress-side edit synced back, or
a bulk import of an existing site's history) into our own DB — the post didn't just go live,
it went live somewhere else, possibly years ago. Firing a newsletter campaign or a LinkedIn
post for every row of a historical import would be a real, user-visible spam bug, not a fix.
The generalized audit rule from the sibling doc ("categorize each hit: does it produce a
user-facing action the new pass should cover, or does it legitimately stay out of scope")
needs this concrete criterion added for any "publish/status-changed" fan-out: *is our own code
the one initiating a NEW publish action, or is it reconciling a status that was already set
externally?* Only the former should fan out.

**Secondary confirmation — resuming abandoned WIP safely:** the prior session's uncommitted
work (found via `git worktree list` matching the task ID, per
[[gh-pr-list-open-state-false-empty-crosscheck-worktree]]) was ~5.5 hours stale with no
running dotnet/vbcscompiler process tied to it specifically — confirmed dead rather than a
live concurrent session before building on it. Its own `ChannelFanOutHelper` abstraction and
non-throwing/logged-failure design were solid and reused as-is; only the call-site coverage
was incomplete.

**How to apply:** when a task/QA report says "X is registered but never invoked" for any
`PostStatus`-like state transition, `grep` every assignment site of that state up front, not
just the one or two the report names. Then split hits into two buckets before wiring
anything: (1) our own code originating a fresh transition → wire the fan-out; (2) our code
mirroring/reconciling an already-external transition (sync, import, migration backfill) →
leave unwired, and say so explicitly in the PR body so a reviewer doesn't file it as a missed
call site.

**Third confirmation, task 302 (Step 12, X/Twitter publisher, PR #493, merged 2026-05-11):**
same-day live QA (2026-08-26) hit the identical gap on this third sibling too — `XPublisher`
(`ChannelType.X`) is a normal `IChannelPublisher` implementation, so `ChannelFanOutHelper`'s
generic `PublishAsync(post, channels, ct)` in PR #713 fixes X's fan-out for free once #713
merges, with zero X-specific code needed. Verified directly rather than trusting the
cross-reference: grepped `IMultiChannelPublisher` on `develop` and confirmed it was still only
referenced in the DI registration + its own interface/impl (no call site existed yet, PR #713
still open/CI-red at time of writing). Routed to `needs input` with no new PR — same as 303 —
citing the second, genuinely distinct blocker: `X:ClientId`/`X:ClientSecret` are blank in
`appsettings.json` and no matching credential exists anywhere in vault (checked via
`vault-api.py search twitter`, which usefully still dumped a real "0 results" at the very end
despite the noisy full-project listing that precedes it). **Generalizes the pattern:** any
`IChannelPublisher` sibling added under this umbrella (Step 13 Newsletter, and whatever comes
after 18) inherits the SAME two-part shape — a shared, already-fixed-elsewhere fan-out gap
(check PR #713's merge state first, don't re-wire) plus its OWN channel-specific OAuth
credential gap (check vault + `appsettings.json` for that channel's `ClientId`/`ClientSecret`
before assuming it's agent-doable).
