---
title: coachingplatform (JengoWork board 8) ships one giant shared PR per sprint, bundling ~19 tasks at once
source: JengoWork task 431 (publieksvragen-dashboard), PR #9 (<github-org>/coachingplatform)
type: pattern
date_integrated: 2026-08-16
tags: [jengowork, coachingplatform, review-protocol, scope-boundary, shared-pr]
relevance_to_jengo: changes how a REVIEW-dispatch on this board (and any board with the same delivery habit) should scope its merge decision
---

# coachingplatform ships one shared PR per sprint, not one PR per task

## Core claim

`<github-org>/coachingplatform` PR #9 (`feat/edino-demo-tenant`, 18 commits) is the delivery vehicle
for **13 separate JengoWork board-8 tasks simultaneously**: 393-399, 406-410 (explicitly named
in the PR's own body) plus 431 (publieksvragen-dashboard — added later, not reflected in the PR
body's task list, discoverable only via `git log --oneline` for a commit message naming the
feature). At review time all 13 tasks sat in `review` status at once, each with its own agent
comment independently claiming the same PR link.

## Why this happens

This repo's `AGENT_PROGRESS.md` documents deploy as fully manual (`npm build -> dotnet publish ->
pack-deploy.py -> FTP swap`, no CI/CD). A single implementing session evidently built a whole
sprint's worth of features on one long-lived feature branch, deployed *that branch* directly to
production for live testing (not `main` — the PR was never merged), and let each feature's own
JengoWork task link back to the same PR as evidence. "Getest op productie" in a task comment on
this board does not imply the PR was merged; it implies the feature branch itself was manually
deployed.

## The scope trap for a REVIEW dispatch

A REVIEW-dispatch for ONE of these tasks (e.g. 431) can verify that task's own commit is correct,
complete, and — via a real local run — working end-to-end, entirely independent of the other 12
tasks bundled into the same PR. But the PR itself:
- is **not mergeable** (`mergeable: CONFLICTING` against `main` at review time)
- bundles work for 12 *other* tasks this review never touched (multi-tenant white-labeling, a
  full tests-module, a groepen-module, i18n, AI-persona, email/SMTP, deploy config rewrite)
- has those 12 other tasks independently sitting in `review` too, meaning other dispatches are
  very likely to hit this exact same PR concurrently

Resolving the merge conflicts and merging PR #9 to close out task 431 would silently
rubber-stamp all 12 sibling tasks' work without ever reviewing it, and risks colliding with a
concurrent session doing the same for one of the sibling tasks. This is the same underlying
caution as [[stacked-pr-base-deleted-auto-close-recovery]]'s "don't cross scope into work another
task/session may own" — but the trigger here is a *single* PR intentionally serving many tasks by
project convention, not a stacked-PR chain.

## Resolution used (task 431)

Verified the task's own commit (`55e21ea`) in isolation: `dotnet build` clean, `npm run build`
(tsc + vite) clean, then spun up the app in a throwaway `git worktree` and drove the real HTTP
flow (public chat -> anonymized log -> coach dashboard; driehoekschat -> anonymized log;
tenant-isolation cross-check; AI-analysis 3-question gate + no-key fallback) — full independent
live verification without ever touching the PR's mergeability. Posted a comment stating the
task's own deliverable is confirmed correct and working, named the shared-PR/merge-conflict
situation explicitly, and left the actual PR #9 merge as an unresolved batch decision rather than
resolving it solo. Status -> `feedback` (JengoWork review ceiling; verdict delivered, nothing
further agent-doable on this specific task).

## Implication for Jengo

On this board (and any board with the same manual-deploy, no-CI habit), **do not treat "the PR
is open + task claims it's live" as evidence the PR is close to merge, or that reviewing one
task's commit means the PR is ready to merge.** Check the PR's own commit list
(`gh pr view N --json commits`) for how many *other* feature commits it carries, and check
whether other same-board tasks are also currently in `review` pointing at the same PR number
before deciding whether a merge is this task's call to make alone.

## Addendum (2026-08-16, JengoWork task 389, same day, 3rd+ confirmed occurrence)

Task 389 (Kennisbank profielgeneratie) independently hit the identical situation and arrived at
the identical resolution before finding this doc: verified the task's own slice
(`KennisbankEndpoints.cs`'s `POST /api/kennisbank/profiel`, `PersonaHulp.cs`, `Kennisbank.tsx`) via
code review + a clean isolated `dotnet build`/`npm run build` on the pure PR branch (no merge with
`main` attempted) + a live production check of the underlying kennisbank→persona→chat pipeline
(the production chat endpoint returned real tenant-specific pricing
facts) — then posted one comment and moved to `feedback` without touching PR #9's mergeability.

Two things confirmed beyond the original doc:
1. **`git worktree list` showed two OTHER concurrent worktrees already checked out against this
   exact repo at review time** (`coachingplatform-387-verify`, `coachingplatform-406-review`) —
   empirical proof, not just a predicted risk, that multiple review dispatches hit this same
   shared PR simultaneously. Confirms the "risk of colliding with a concurrent session" warning
   above is a live, ongoing condition on this board, not a one-off.
2. **`PROJECT_MASTER_MAP.md`'s own entry for this repo explicitly frames PR #9 as the owner's own
   actively-developed branch** ("the owner personally drives large feature branches directly, with
   Claude Fable co-authoring... commits land straight on `feat/*` branches, not via
   ClickUp/JengoWork task dispatch"), still receiving commits the same morning as this review.
   This adds a second, independent reason beyond "scope isolation" not to merge solo: it isn't
   just bundling sibling *tasks*, it's a human's own in-progress work session.

Net: three (431, and now 389, plus whichever task the 387/406 worktrees belong to) independent
review sessions on the same day converged on the same isolate-verify-flag-don't-merge pattern —
strong signal this is the correct standing default for this board, not something that needs
re-deriving per ticket. A future REVIEW dispatch on any board-8 task still pointing at PR #9 can
skip straight to this resolution.

## Second occurrence (task 387 + 389, same session day) — a live concurrent merge in progress

Reviewing task 387 (intake-chat) surfaced two refinements to the pattern above:

**Two sibling tasks can share ONE commit, not just one PR.** Task 387's "klaar en live" comment
and sibling task 389's (profielgeneratie) were posted 1 second apart, both citing PR #9, because
both features ship in the exact same commit (`e5300f1c feat: tenant self-service signup +
kennisbank-onboarding`) — the commit message itself bundles two conceptually distinct features.
Cherry-picking or "the task's own commit" isn't always a single-task unit here; check the commit
message for an "and" before assuming one commit maps to one task.

**Check for a LIVE concurrent session before doing anything with the PR at all.** `git worktree
list` on the base repo showed a second worktree (`coachingplatform-389-review`, branch
`review/389-pr9-merge-check`) already mid-`git merge` with real conflict markers — and a touched
file's mtime matched the wall clock to the minute, proving a sibling session was actively resolving
PR #9's merge RIGHT NOW, for the sibling task. This is stronger and cheaper evidence than anything
inferable from ClickUp comments alone. Do not touch that worktree/branch (same caution as
[[stacked-pr-base-deleted-auto-close-recovery]]'s "don't cross scope into work another session may
own", but detected via `git worktree list` + file mtime rather than a comment thread).

**Deferring the PR-merge question doesn't mean skipping verification — it means isolating it.**
Task 431's "verify the task's own commit in a throwaway worktree, independent of PR mergeability"
technique (documented above) is exactly what makes this safe: checked out a THIRD, brand-new
worktree at the bare commit `e5300f1c` (not the PR head, to exclude ~10 later unrelated commits),
built clean, ran the app, and drove the real `intake-chat`/`intake-bewaar` HTTP flow with a login
against seeded demo-tenant data — all without going anywhere near the conflicted merge worktree.
Confirms the underlying deliverable is genuinely correct and complete; only the batch-merge
decision remains open. Two ClickUp comments were justified here (not a single-comment violation):
the first covers the scope-mismatch/deferral finding, the second reports a materially new event
(completed live verification) that the first comment could not have included yet.

## Addendum (2026-08-16, JengoWork task 410, same day, 4th+ confirmed occurrence)

Task 410 (deploy persists tenant data) hit the same shape independently. Verified via direct code
reading on the PR branch rather than a live run: the final commit on the branch (`a5dd1ab`)
supersedes an earlier, wrong-direction attempt (`bcd75d4`, which deleted tenant DBs to force
re-seed — the opposite of the ticket) with the correct behavior — `pack-deploy.py` now excludes
each tenant's `coach.db`/`instellingen.json` from the zip, `server-deploy.py` no longer deletes
them, and both `TenantInitService.cs` (`CREATE TABLE IF NOT EXISTS` + try/catch `ALTER TABLE`) and
`Seed.cs` (`if (db.X.Any()) return;` guards) already carried the idempotent-seed/migration
infrastructure the ticket asked for, pre-existing on `main` before this branch even started. All
four acceptance criteria confirmed met by reading, not by trusting the task's own "klaar en live"
comment.

Also attempted (then aborted) a `git merge origin/main` into the PR branch to gauge real conflict
size before deciding whether to resolve it solo: 12 files conflict (`CoachDbContext.cs`, five
endpoint files, `Program.cs`, `GesprekService.cs`, `LlmService.cs`, two generated `wwwroot` build
artifacts, `Trainingen.tsx`), genuinely semantic in places (main's small targeted fixes landing in
the same functions the epic branch rewrote for multi-tenancy) — confirms this is real engineering
work, not a mechanical rename-conflict a review session should attempt as a side effect of one
ticket. Own worktree for this (`coachingplatform-389-review`, reused from the task-389 session
above) was itself removed mid-session by a concurrent worktree-pool operation while two fresh ones
(`coachingplatform-387-verify`, `coachingplatform-406-review`) appeared — direct, repeated
empirical confirmation that this board keeps multiple review dispatches on this repo genuinely
concurrent, not just theoretically possible.

Posted the verified-correct-but-unmerged finding as one comment and moved to `feedback`, same as
389 and 431. Four independent same-day sessions now converge on identical handling — this is the
settled default for board 8, not a per-ticket judgment call.

## Addendum (2026-08-16, JengoWork task 398, same day, 5th+ confirmed occurrence)

Task 398 (Groepen-module) hit the same shape, but with zero PR link anywhere in the comment
thread at all — the task's single comment ("Live: beheer > tab Groepen...") only described a
manual live test, with no URL. Located the work by matching the task's own Dutch description
text against PR #9's commit list (`gh pr view 9 --json commits`): commit `8416aca "feat:
tests-module en groepen-module"`'s message body names `Groep/GroepLid/GroepToegang` and
"Selectieve toegang per groep" almost verbatim from the task description. Isolated a brand-new
throwaway worktree at that exact commit (`git worktree add ... 8416aca --detach`, not the PR
head), confirmed `dotnet build` + `npm run build` (tsc + vite) both clean, then ran the real
backend on a scratch port and drove the full HTTP flow end-to-end: created a test + a group via
the coach API, added one seeded demo user as the sole member, restricted a test and a training
to that group, confirmed the member kept access (200) while a non-member both disappeared from
the list and got 404 on direct GET, then lifted the restriction and confirmed visibility
returned to everyone. Matches (and independently reproduces) the exact "lid thomas ziet beperkte
test, niet-lid priya kreeg 404" claim from the task's own comment. Posted one comment, moved to
`feedback`, did not touch PR #9. Fifth same-day independent session converging on identical
handling with zero deviation — reinforces this is fully settled, not something to re-derive.

## Addendum (2026-08-16, JengoWork task 413, same day, further confirmed occurrence — new verification technique)

Task 413 ("AI-planning voor trainingen", chat-gestuurd rooster) hit the same shape again — same
pattern, same resolution (isolate commit `9bb7420`, `dotnet build` + `npm run build`/tsc clean,
verify live, post one comment, `feedback`, don't touch PR #9). What's new: this feature is
itself an **AI chat that generates content** (a coach describes a training series in natural
language, an LLM proposes concrete dates/times, the coach approves an upsert). The dev
`appsettings.json` on this branch ships with `Llm:ApiKey` empty — there is no way to locally
re-run the actual chat exchange the task claims happened. Two things made verification possible
anyway, without needing a browser or a local LLM key:

1. **Production's own `Llm:ApiKey` is populated** (unlike the dev config) — a live authenticated
   `POST /api/trainingen/ai-chat` against the production deployment (login
   via `POST /api/auth/login` with `{gebruikersnaam, wachtwoord, tenant}`, not a URL-path
   sub-route — tenant selection is a body field / `X-Tenant` header, not part of the API path)
   returned a real, contextual LLM reply, not the code's `GeenLlm` fallback string. Confirms the
   chat endpoint is genuinely live-wired end-to-end in production, something a code read alone
   cannot prove.
2. **The claimed real-world OUTCOME is independently checkable against literal facts, without
   re-running the AI at all.** The task description makes a falsifiable claim ("3 lunchsessies om
   de twee weken op donderdag correct gepland en toegepast" — 3 lunch sessions, every two weeks,
   on Thursdays, correctly planned and applied). `GET /api/trainingen` on the `the owner` tenant (the
   one whose seed data is AI-training/workshop-themed, not `manon`'s yoga-themed default tenant —
   checked the wrong tenant first and found nothing, which is itself worth noting: a multi-tenant
   demo app can have the SAME feature's live evidence sitting on a DIFFERENT tenant than the
   default one) returned exactly 3 new records beyond the original 5 seeded trainings — id 6/7/8,
   titled "Lunchsessie 1/2/3", dated `2026-09-03`/`09-17`/`10-01`. Static date math (14-day gaps)
   plus a day-of-week check on each date (all three landed on Thursday) match the claim exactly,
   and the pre-existing ids 1-5 were still present unmodified, independently confirming the
   upsert-only/never-delete acceptance criterion.

This generalizes beyond this one task: **when a task's deliverable is "an AI generated X and it
was applied," and no LLM key is available to re-run the generation locally, look for a literal,
falsifiable factual claim in the task text (specific dates, a day-of-week pattern, a count, a
naming sequence) and check it directly against live production data** — this is often stronger
evidence than a synthetic re-run would be, since it's the actual real-world output being graded,
not a fresh sample that might differ from what the coach actually approved. Also worth the
reminder: when a multi-tenant app's demo seed data is thematically split across tenants (yoga
vs. AI-workshops here), check the RIGHT tenant for a feature's live evidence, not just the
default one — an empty result on the default tenant is not evidence of failure.

## Addendum (2026-08-16, JengoWork task 380, same day — duplicate task ID, not just duplicate commit)

Task 380 ("Send welcome email automatically after intake submission") turned out to be a
**literal duplicate ClickUp/JengoWork ticket** for the exact same feature already tracked,
reviewed, and fixed under task 414 ("E-mailsysteem: SMTP via vault, wachtwoord-reset en
welkomstmail") — not just two tasks whose work happens to share one commit (the 387/389 case
above), but two independently-created task IDs describing the identical deliverable. A prior
session had already left a diagnosis-only comment on 380 naming 414 as the real tracker, but
never actuated a status change — and in the meantime 414 had moved forward (its own
SMTP-vault-script review fix landed on PR #9). Re-verified the diagnosis still held by reading
`PubliekEndpoints.cs`'s `/api/intake` handler directly off the PR branch (`?ref=feat/edino-demo-
tenant`) rather than trusting the stale comment: confirmed the welcome-mail block sends the
deelnemer's first name and `tenantCtx.Instellingen.CoachNaam`, satisfying 380's Done-when
criteria with zero code the PR's review under 414 hadn't already covered. Posted one comment
naming 414 as the tracking task, moved 380 straight to `feedback` (no separate implementation,
no separate PR — nothing left for 380 itself to review).

**Implication:** when a board-8 task's own comment thread names another task as covering the
same PR/feature, don't just re-actuate the stale recommendation verbatim — but also don't
re-derive a full review from scratch. Re-check the CURRENT state of the code (the shared branch
moves fast, multiple times a day) and the CURRENT state of the sibling task, then close out with
one comment. A "duplicate task" verdict is exactly as valid a `feedback`-ceiling outcome on this
board as "verified working, unmerged" — see also the fixed [[coachingplatform-sync-smtp-vault-
script-wrong-drive-hardcoded-414]] entry, whose fix task 380 ended up depending on for its own
verification.

## Addendum (2026-09-19) — the deferred batch decision resolved itself by closure, not merge

The "unresolved batch decision" every addendum above left open never got resolved by merging.
PR #9 was eventually CLOSED unmerged (`mergeable: CONFLICTING`, branch deleted from `origin`) —
silently discarding every task's work on that branch that hadn't separately been re-shipped
through its own PR by then. Task 918 (read-aloud TTS) was the confirmed casualty: reviewed and
approved on this branch back in the 431/389/387/410/398/413 timeframe, then gone with zero
ClickUp trace when the branch closed. See [[coachingplatform-tts-voice-input-sibling-branches-
unaware-918]]'s 2026-09-19 addendum for the full recovery. Net lesson for this doc: "verified
correct, unmerged" (this doc's own standing resolution for every addendum above) is not a stable
end state on this repo — it's a ticking clock. A future review hitting this same shared-PR
pattern should treat "still open, still unmerged" as elevated risk the longer it persists, not
neutral status quo.

## Connections
- [[coachingplatform-instellingenservice-singleton-tenant-scope]]
- [[jengowork-coaching-platform-board8-coachingplatform-repo-mapping]]
- [[stacked-pr-base-deleted-auto-close-recovery]]
- [[concurrent-worktree-dispatch-detection]]
- [[coachingplatform-sync-smtp-vault-script-wrong-drive-hardcoded-414]]
- [[coachingplatform-tts-voice-input-sibling-branches-unaware-918]]
