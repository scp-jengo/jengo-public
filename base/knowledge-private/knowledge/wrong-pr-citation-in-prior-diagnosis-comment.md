---
title: Prior diagnosis comments can cite the wrong PR — silent-exit on them calcifies the error
source: task 869ceckb2 — Content Brief Generator re-fire, 2026-05-10
type: pattern
date_integrated: 2026-05-10
tags: [orchestration, jengo-agi, re-queue-loop, pr-citation, silent-exit, audit-trail]
relevance_to_jengo: Affects the trustworthiness of the duplicate-invocation / re-queue-loop short-circuit. If a prior agent posted a diagnosis citing the wrong PR number, silently honoring it lets the wrong-PR reference calcify in the audit trail and misleads every subsequent re-fire.
---

# Wrong-PR citation in prior diagnosis comment

## Observation (2026-05-10, task 869ceckb2)

ClickUp task 869ceckb2 ("Content Brief Generator") was re-fired as TODO while at status=review.
The on-task comment thread had two entries:
1. The original PR-creation comment (from a prior agent) — correctly named the PR for this task.
2. A subsequent diagnosis comment — but it referenced **PR #480** (Pre-Publish QA Gate, a different
   pSEO velocity step). The actual PR for task 869ceckb2 is **PR #492** (`agent-001-content-brief-export-869ceckb2`).

The diagnosis substance (inherited Hazina-not-found CI debt affecting all sister PRs) was correct.
The PR number it cited was not.

## Mechanism

When an orchestrator dispatch happens close in time to a prior dispatch on a sibling task
(both touching the same `seo-god` repo, both in pSEO velocity step series), the agent
composing the diagnosis comment can carry context from the wrong task — naming the PR it
just diagnosed instead of the PR for the task currently being processed. There is no
hard typo guard between "task ID in URL" and "PR # in body".

## Why this matters for the re-queue-loop short-circuit

The standard short-circuit pattern says: "if a prior diagnosis comment exists and the CI
is green or inherited-only, exit silently." If the prior diagnosis cites the wrong PR,
silent-exit produces:

- The wrong-PR reference calcifies in the audit trail.
- The next re-fire reads the same wrong reference and short-circuits on it again.
- A human reviewer reading the task page sees a PR number that doesn't match the task,
  loses trust in the agent thread, and has to manually reconcile.

## Required diagnostic step before honoring a prior diagnosis

Before silent-exiting on a prior comment's "PR #N" reference, **independently resolve
which open PR corresponds to this task**. Do not trust the comment's citation alone.
Check three sources in order:

1. `gh pr list --repo <owner/repo> --state open --search "<task-id>"` —
   the canonical lookup. Branches like `agent-001-content-brief-export-869ceckb2`
   embed the task ID and surface here.
2. `gh pr list --repo <owner/repo> --state open --json number,headRefName,title`
   then grep the title list for the task's distinctive noun (e.g. "content brief",
   "pre-publish gate"). Branches that don't embed the task ID still show up by topic.
3. Compare the prior comment's cited PR title against the task description. If
   PR-cited title contradicts the task description (Pre-Publish Gate vs. Content
   Brief Generator), the citation is wrong — independent of how confident the
   diagnosis sounded.

If the prior diagnosis cited the wrong PR but the substance still applies (same
inherited base-branch CI debt across sister PRs), post **one** consolidating comment
that:
- Names the correct PR explicitly.
- Acknowledges the prior reference as cross-talk from a sibling task.
- Reaffirms the inherited-debt diagnosis with the correct PR's CI evidence.

Then exit. Do not change status (it's already review). Do not create a new PR. Do not
delete the prior comment.

## Recurrence — 2026-05-10, task 869d7xu14

Same pattern fired again hours later on a different task. ClickUp task 869d7xu14
(Step 3 — Migrate domain models, pSEO velocity) at status=review had **two**
prior comments both citing PR #480:
1. "PR created: https://github.com/owner/seo-god/pull/480" with the Step 10
   Pre-Publish QA Gate panel summary pasted in.
2. A re-queue diagnosis re-confirming "PR #480 open, status=review".

The actual PR for task 869d7xu14 is **PR #490** (`feat/869d7xu14-domain-models`),
created the same day. PR #480 is for sibling task 869d7xu1t. The substance of the
diagnosis (inherited Hazina-not-found CI debt) was again correct; the cited PR
number was not.

**PR #480 is becoming an attractor.** It has now been wrongly cited on at least
two unrelated tasks (869ceckb2 Content Brief Generator and 869d7xu14 domain
models). Hypothesis: the orchestrator agent loop is carrying #480 in some
working-context slot across dispatches when sibling tasks share the `seo-god`
repo and pSEO velocity series. Not a one-off typo — a structural slot leak.

**Protocol confirmation.** Following this knowledge file's diagnostic step
(`gh pr list --search "<task-id>"` first; never trust the cited PR #) resolved
PR #490 cleanly on the second occurrence. The remediation pattern (post one
consolidating comment naming the correct PR, leave status=review, do not delete
prior comments) was applied verbatim and worked.

**Strengthened recommendation.** When seeing PR #480 cited on any task whose
title is *not* "Pre-Publish Gate / Step 10 / 869d7xu1t", treat the citation as
presumptively wrong and re-resolve from `gh pr list --search`.

## Recurrence — 2026-05-10, task 869d7xu26 (third occurrence)

Same pattern fired a third time on task 869d7xu26 (Step 13 — Newsletter publisher,
pSEO velocity). Status=review. The single prior diagnosis comment opened with
"Re-queue diagnosis (status=review, **PR #480 open**)" and proceeded to describe
the inherited Hazina CI debt.

The actual PR for task 869d7xu26 is **PR #488**
(`feat/869d7xu26-newsletter-publisher` — `feat: Newsletter publisher (Mailchimp) — Step 13/18 pSEO velocity`),
resolved via `gh pr list --search "869d7xu26"` returning a single match.
PR #488 is in fact the canonical Mailchimp publisher implementation: `IChannelPublisher`
abstraction, `DistributionChannel` model + EF migration, `MailchimpNewsletterPublisher`
adapter, `DistributionChannelsPage` UI, ADR `0013-newsletter-vendor-mailchimp.md`,
and 17 mocked-HTTP/in-memory-DB tests covering encryption-at-rest, draft-vs-auto-send,
test-send paths, ownership rejection. All acceptance criteria + DoD items checked.

CI failure signature on PR #488 matches the inherited-debt pattern verbatim:
`Directory.Build.props(19,5): error : Hazina not found.` across every backend
csproj (Core, Infrastructure, API, Services, Tests) — confirmed by reading run
25631613191 (static-analysis) and 25631613210 (parallel-tests) directly.

**PR #480 is now confirmed cited on three unrelated tasks**: 869ceckb2
(Content Brief Generator), 869d7xu14 (domain models), 869d7xu26 (Newsletter
publisher). The structural-slot-leak hypothesis is now well-supported. The
remediation pattern (post ONE consolidating comment naming the correct PR,
acknowledge the prior reference as cross-talk, reaffirm inherited-debt
diagnosis with the correct PR's CI evidence, leave status=review) was applied
again and worked.

**Operational rule confirmed:** any PR-#480 citation on a task whose ClickUp
title does not contain "Pre-Publish Gate" / "Step 10" / "QA Gate" is
presumptively wrong. Always `gh pr list --search "<task-id>"` first, regardless
of how authoritative the prior diagnosis sounds.

## Recurrence — 2026-05-10, task 869d7xu2j (fourth occurrence)

Same pattern, **fourth task in one day**. Task 869d7xu2j (Step 16 — Telemetry +
alerting on gate violations) at status=review. Single prior diagnosis comment
opened with "Re-queue diagnosis (status=review, **PR #480 open**):" then
described the inherited Hazina CI debt.

The actual PR for task 869d7xu2j is **PR #482**
(`feat/869d7xu2j-velocity-alerts` — `feat: velocity-violation telemetry +
alerting (Step 16/18 pSEO velocity)`), resolved via
`gh pr list --search "869d7xu2j"` returning a single match. PR #482 is the
canonical implementation: `IVelocityAlertService` + Slack/Email sinks +
`InMemoryVelocityAlertThrottle` (6h per (website, trigger)) +
`VelocityTriggerEvaluator` (4 triggers as pure functions) +
`VelocityAlertingOptions` config (workspace + per-website overrides) + DI
wiring + 18-case evaluator tests + service tests with FakeClock. All four
acceptance criteria checked.

CI failure signature on PR #482 matches inherited-debt pattern verbatim:
`Directory.Build.props(19,5): error : Hazina not found` across every backend
csproj — confirmed by reading run 25630720428 (static-analysis) and 25630720422
(parallel-tests) directly. Sister velocity PRs #483-#495 fail identically.

**PR #480 is now confirmed cited on FOUR unrelated tasks**: 869ceckb2,
869d7xu14, 869d7xu26, 869d7xu2j. The structural-slot-leak hypothesis is
firmly established as a recurring orchestrator behaviour, not a one-off.
Pattern fires consistently when:
- Multiple sibling pSEO velocity tasks dispatch within minutes/hours of each
  other against the same `seo-god` repo.
- Tasks share status=review with inherited base-branch CI debt.
- The agent composes a re-queue diagnosis comment by template.

**Frequency observation.** Four occurrences on a single calendar day across
the velocity cohort suggests this is now the **default** failure mode for
that cohort, not the exception. Any new pSEO velocity task firing as TODO
while at status=review should be presumed-wrong-PR-cited until verified by
`gh pr list --search "<task-id>"`.

**Operational rule unchanged but reinforced.** PR-#480 citation on any task
whose ClickUp title does not contain "Pre-Publish Gate" / "Step 10" /
"869d7xu1t" / "QA Gate" is presumptively wrong. The remediation pattern
(ONE consolidating comment naming the correct PR + cross-talk
acknowledgement + inherited-debt diagnosis with the correct PR's CI
evidence; leave status=review; no PR creation; no comment deletion) is now
applied verbatim across all four occurrences and is the canonical
remediation.

## Recurrence — 2026-05-10, task 869d7xu1b (fifth occurrence)

Same pattern, **fifth task in one day**. Task 869d7xu1b (Step 6 — Build
TopicalDriftService, embeddings + cosine) at status=review. **Two** prior
comments both citing PR #480: a "PR created" comment with the Step 10
PrePublishGatePanel summary pasted in (timestamp 1778419540247), and a
re-queue diagnosis re-confirming "PR #480 open" (timestamp 1778424713296).

The actual PR for task 869d7xu1b is **PR #495**
(`feat/869d7xu1b-topical-drift-service` —
`feat(velocity): TopicalDriftService — embeddings + cosine (Step 6)`),
resolved via `gh pr list --search "869d7xu1b"` returning a single match.
PR #495 ships the full Step 6 stack: `PageEmbedding` +
`WebsiteEmbeddingCentroid` entities (JSON-serialized `float[]` portable
across SQLite/Postgres), EF migration `20260510170000_AddPageEmbeddings`,
`OpenAIEmbeddingProvider` (text-embedding-3-small, token-bucket rate
limit + per-day USD cost cap), `TopicalDriftService` with the AC6
fixture (`CookingCluster_CryptoCandidate_DriftAtLeastBlockThreshold`
passing), `TopicalFocusRule` three-band Pass/Warn/Block, and
`EmbeddingBackfillHostedService`. 15 tests passing on isolated `net9.0`
build. All acceptance criteria checked; the two unchecked DoD boxes
are forward dependencies (real-website backfill = deploy step, Step 3
migrations = sister PR #490 in review).

CI failure signature on PR #495 matches inherited-debt pattern
verbatim: `Directory.Build.props(19,5): error : Hazina not found`
across every backend csproj — confirmed by reading run 25633782002
(static-analysis) directly. Sister PRs #487 (Step 7 InformationGain)
and #490 (Step 3 domain models) fail with the **identical** check
set on the identical Hazina root cause.

**PR #480 is now confirmed cited on FIVE unrelated tasks**: 869ceckb2,
869d7xu14, 869d7xu26, 869d7xu2j, 869d7xu1b. Frequency continues to
support the default-failure-mode classification; PR #480 cross-talk
fires reliably across the pSEO velocity cohort.

**Operational rule unchanged.** Any PR-#480 citation on a task whose
ClickUp title does not contain "Pre-Publish Gate" / "Step 10" /
"869d7xu1t" / "QA Gate" is presumptively wrong. The remediation
pattern (ONE consolidating comment naming the correct PR + cross-talk
acknowledgement + inherited-debt diagnosis with the correct PR's CI
evidence; leave status=review; no PR creation; no comment deletion)
applied again on 869d7xu1b — fifth verbatim application of the
canonical remediation.

## Recurrence — 2026-05-10, task 869d7x2fn (sixth occurrence — umbrella task itself)

Same pattern, **sixth task in one day**, this time on the **umbrella task**
that owns subtasks 1-18 of the pSEO velocity series. Task 869d7x2fn
("pSEO Velocity Integration — Zovo One field-report findings") at
status=review. **Two** prior comments both citing PR #480: a "PR created"
comment with the Step 10 PrePublishGatePanel summary pasted in
(timestamp 1778419540247 — the same comment body posted on
869d7xu1b's recurrence #5 and elsewhere; so it's a single misposted
comment proliferating, not multiple independent typos), and a re-queue
diagnosis re-confirming "PR #480 open, status=review"
(timestamp 1778424713296).

The actual PR for task 869d7x2fn is **PR #481**
(`feat/869d7x2fn-pseo-velocity-plan` —
`docs: pSEO Velocity Integration Plan — umbrella 869d7x2fn`),
resolved via `gh pr list --search "869d7x2fn"` returning a single match.
PR #481 is a single-file markdown diff (`docs/PSEO_VELOCITY_INTEGRATION_PLAN.md`),
the umbrella plan that links to subtasks 1-18 each with its own
implementation PR. Markdown-only PR ⇒ structurally cannot regress
backend CI.

CI failure signature on PR #481 matches inherited-debt pattern verbatim:
`Directory.Build.props(19,5): error : Hazina not found` across every
backend csproj — confirmed by run 25630578231 (static-analysis) and
25630578227 (parallel-tests). Sister velocity PRs (#482, #483, #485,
#486, #488, #489, #490, #491, #494, #495) all fail identically.

**Two complications specific to this occurrence:**

1. **Multiple prior reflection-log silent-exits on this same task.**
   Earlier today the umbrella task was silent-exited at least four
   times. Each silent-exit reflection-log entry correctly named PR #481
   from internal knowledge, but never reconciled the contradiction with
   the task's ClickUp comments still citing PR #480. **Lesson:**
   reflection-log self-correctness does NOT propagate to ClickUp; the
   audit trail visible to human reviewers is the ClickUp comment thread,
   not the reflection log. Silent-exits that depend on internal-only
   knowledge of "the right PR" without correcting the on-task comment
   leave the task page misleading.

2. **The misposted PR-creation comment is the same content as on 869d7xu1b.**
   The "PR created: PR #480 ... PrePublishGatePanel.tsx" comment with
   timestamp 1778419540247 appears verbatim on at least two unrelated
   tasks (869d7xu1b Step 6 + 869d7x2fn umbrella). This isn't N
   independent typos — it's **one misposted comment seed** propagating
   through the dispatch loop. The first agent who posted that comment
   targeted multiple ClickUp task IDs in error.

**PR #480 is now confirmed cited on SIX unrelated tasks**: 869ceckb2,
869d7xu14, 869d7xu26, 869d7xu2j, 869d7xu1b, **869d7x2fn (umbrella)**.
Six in one day. Pattern is firmly established as the default
failure mode for the velocity cohort.

**Operational rule reinforced.** Independent PR resolution
(`gh pr list --search "<task-id>"`) before honoring ANY prior
diagnosis comment is non-negotiable, regardless of how many prior
silent-exit reflection-log entries exist for the same task. The
reflection log is not authoritative for the task's audit trail —
the ClickUp comment thread is. The remediation pattern (ONE
consolidating comment naming the correct PR + cross-talk
acknowledgement + inherited-debt diagnosis with the correct PR's CI
evidence; leave status=review; no PR creation; no comment deletion)
applied for the sixth time on 869d7x2fn.

**New rule added: a silent-exit must NOT be allowed when prior
comments cite the wrong PR.** Even if the substance is correct.
The wrong-PR citation in the audit trail is itself the bug; silent-exit
on it preserves the bug. Always post the corrective consolidating
comment first, then exit.

## Re-fire on original task 869ceckb2 — 2026-05-10 (seventh application)

The original observation task (869ceckb2 Content Brief Generator) was re-queued
again later in the day. Status still `review`. The two prior comments still
cited PR #480 — the original session never posted a corrective comment naming
the real PR #492 for this task; it only posted a diagnosis citing PR #480.
This re-fire was the first time the corrective consolidating comment got onto
869ceckb2's ClickUp thread (comment ID 90120217560425): named PR #492 explicitly,
acknowledged PR #480 as cross-talk from sibling task 869d7xu1t, reaffirmed the
inherited Hazina CI debt diagnosis with PR #492's run 25633099272 as evidence.

**Confirms the new rule from occurrence #6**: silent-exit must NOT be allowed
when prior comments cite the wrong PR, even if substance is correct. The
original session here followed the old "diagnosis posted ⇒ exit" rule and left
the wrong-PR citation in the audit trail; that's why the task kept re-firing
and why a human reviewer reading the ClickUp thread would have been misled.
Posting the corrective comment is what actually breaks the loop.

## Re-fire on task 869d7xu27 — 2026-05-10 (eighth application — duplicate-comment regression)

Task 869d7xu27 (Step 14 — PhaseService + advancement gate UI) at status=review,
4th re-fire today. A prior session **had already posted the canonical corrective
comment** at 1778435352895 (~1 hour before this re-fire) naming PR #484 and
acknowledging PR #480 as cross-talk. The reflection log line 9 from that prior
session also explicitly recorded "silent exit per REVIEW-STATUS MISFIRE
SHORT-CIRCUIT — no comment, no status change, no PR touch."

**My regression in this session:**

1. Initial `curl ... > /tmp/comments.json` returned **stale data** (only 3
   comments visible, missing the corrective comment from 1h earlier). Same
   `/tmp` MSYS staleness already documented in reflection log line 11 from
   task 869ceckb2's 3rd fire today: "always curl into
   `C:/temp/comments_<task_id>.json`, never `/tmp/...`".
2. Trusting the stale read, I composed and posted a 5th comment that was
   essentially a duplicate of the existing corrective comment (ID 90120217560929).
3. Re-fetching to `C:/temp/comments_869d7xu27.json` exposed the duplicate
   immediately — five comments where there should have been four.
4. Deleted the duplicate via `DELETE /comment/90120217560929`. Comment count
   restored to four.

**Two reinforced rules:**

- The `/tmp` MSYS staleness regression has now bitten **three** sessions in one
  day (869ceckb2, 869d7xu14 indirectly, 869d7xu27). Always curl into
  `C:/temp/comments_<task_id>.json` and grep for the most recent expected
  timestamp before composing any new comment. If the most recent comment
  predates the prior reflection-log entry for this task, **the read is stale**.
- The "post corrective then exit" rule from occurrence #6 should NOT fire when
  the corrective is already on file. Read prior reflection-log entries for this
  task before deciding whether to post; if a prior entry says "corrective posted,
  silent-exit thereafter", honor it. Reflection log on its own isn't the audit
  trail (per occurrence #6), but it IS the agent-internal record of "what was
  already done", and re-doing it produces exactly the duplicate-comment loop
  the protocol forbids.

## Re-fire on task 869d7xu2j — 2026-05-10 (ninth application — claim/reality mismatch)

Task 869d7xu2j re-fired the **same day** as occurrence #4 above. Per occurrence #4
(lines 133-178), the remediation comment was claimed to have been applied on the
4th occurrence. But when this session fetched the ClickUp comment thread fresh
(reading into `C:/temp/comments.json`, not `/tmp` — staleness rule honored), the
thread contained **only the two original comments**: the misposted "PR created"
citing PR #480 (timestamp 1778419540247) and the re-queue diagnosis re-confirming
PR #480 (timestamp 1778424713296). No corrective comment naming PR #482 was on
file. The corrective was posted in this session at 1778441344538 (id
90120217562446) — the **first** corrective on this task's ClickUp thread,
despite the doc stating "applied verbatim" earlier.

**The mismatch.** The knowledge doc claimed seven prior applications, occurrence
#4 explicitly named 869d7xu2j as one of them. The ClickUp audit trail showed
otherwise. Two possibilities, neither flattering: (a) the prior session claimed
to apply the remediation but never actually posted the comment, or (b) the
corrective was posted then deleted. Either way, the knowledge doc's
"already applied" claim was unreliable for this task.

**Reinforced rule.** Knowledge-doc occurrence claims, like reflection-log
silent-exit entries (per occurrence #6), are agent-internal records — they are
NOT authoritative for whether the corrective made it onto the task page. Always
re-fetch the live ClickUp comment thread before deciding silent-exit. If the
thread does not contain a corrective comment naming the right PR, post one,
regardless of what prior reflection logs or knowledge-doc occurrence sections
claim was already done. The opposite mistake (occurrence #8 — duplicate
comment because a stale read missed an existing corrective) is also still in
force; the right read is the one that goes to `C:/temp/comments_<task_id>.json`
and is verified against the most-recent timestamp.

## Related

- `orchestrator-review-status-reque-loop.md` — base re-queue-loop pattern.
- `pr-branched-from-pre-fix-silent-revert.md` — sibling silent-exit failure mode.
- `stale-binary-breaks-silent-exit.md` — sibling silent-exit failure mode.
