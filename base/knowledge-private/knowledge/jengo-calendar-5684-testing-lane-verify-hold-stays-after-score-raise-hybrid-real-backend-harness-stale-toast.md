---
title: Testing-lane pass on Jengo Calendar CAL-22 - verified PASS at test_confidence 80, but the 5265 advance hold still refused testing -> acceptance; plus a hybrid real-backend verify kit and the stale-toast i18n pitfall
source: JengoWork task 5684 (Jengo Calendar CAL-22 i18n, PR #5 merged 712b2cc), testing dispatch 2026-10-17
type: pattern
date_integrated: 2026-10-17
tags: [testing-lane, advance-hold, 5265, test-confidence, jengo-calendar, i18n, playwright, verification, toast]
relevance_to_jengo: a testing agent can do all the work, set an honest passing score, and still be unable to route; and "i18n works" has one blind spot (messages stored as translated text) that a language-switch test must probe on purpose.
---

# 1. The hold survives a score raise (testing-lane variant of [[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]])

Sequence on task 5684: the review session parked the task at `testing` with test_confidence 68
(< 80), and the confidence monitor posted `[CONFIDENCE] test_confidence 68 < threshold 80: parked
for human approval in 'testing'`. A later independent testing pass ran everything, scored
test_confidence 80, and PUT `{"test_confidence":80,"status":"acceptance"}`:

- the score landed (GET read back 80) but the status PUT returned **HTTP 403**
  `held for human approval (test_confidence 68 < threshold 80); agents cannot advance it until a human approves`;
- a second status-only PUT (score already 80) returned the same 403 with the same stale "68" text.

So the hold is a stored flag set at park time (`advance_hold_*`), not re-evaluated against the live
score. Raising the score does not clear it, only a human approve/move does. Consequence for the
testing lane: when the last comments contain a `[CONFIDENCE] ... parked for human approval` notice,
a testing dispatch can verify and score but cannot reach `acceptance`; the honest end state is
"stays in testing, evidence comment posted, human approval needed". Do not loop on the PUT (one retry
is enough to prove it is not a read-before-write ordering issue) and do not post a second comment.
Cheap tell before spending the run: `GET /api/v2/task/{id}` -> `advance_hold_stage` non-null.

# 2. Hybrid verify kit that worked for a UI + small API change (no deploy possible)

The live site was still the old Dutch build, deploying is not an agent action, so:
- `git worktree add --detach <path> origin/develop` (never the base clone), `npm ci`, build both halves;
- run the REAL backend (`ASPNETCORE_ENVIRONMENT=Development`, `Auth__DevUser` set, temp SQLite via
  `ConnectionStrings__Default`, explicit free port) serving the real build output;
- Playwright `page.route('**/api/**')` mocks ONLY what needs Google/Jengo Work (`/api/me` linked flag,
  events, calendars, tasks) and `route.continue_()` for the rest, so employers/templates/shift
  preview/confirm hit the real backend and the real database;
- a throwaway console harness (`<ProjectReference>` to the Web SDK project, fake `IHttpClientFactory`
  returning canned Google JSON, in-memory SQLite, `DataProtectionProvider.Create(tempdir)` with the
  same protector purpose) runs the real `GoogleCalendarService.GetEventsAsync` and proves "event
  without/with empty summary -> `title: null`";
- cleanup: `Get-CimInstance Win32_Process | ? ParentProcessId -eq <launcher pid>` to find the real
  `JengoCalendar.Api.exe` child of `dotnet run`, stop both by PID, `git worktree remove --force`.

**Catalog-driven wrong-language scan** (reusable for any i18next project): flatten en.json/nl.json,
take static fragments (>= 4 chars, `{{x}}` and tags stripped) of every key whose EN != NL, keep those
that occur nowhere in the other language's catalog text, then on every screen assert none of the
OTHER language's exclusive fragments is visible (innerText + aria-label/title/placeholder, lowercased:
CSS `text-transform: uppercase` changes innerText). 85 + 94 fragments, zero hits on all screens.

# 3. Pitfall the scan found: messages stored as translated TEXT do not follow a language switch

`createEvent` / wizard `onDone` do `setToast(t('toast.scheduled'))`, so a toast that is on screen when
the user flips EN -> NL stays English for its ~6 s lifetime ("Scheduled" next to a Dutch UI). Cosmetic,
but the general rule for the i18n standard: keep `{key, params}` in state and call `t()` at render time.
The wrong-language scan only caught it because a toast was open at switch time; a screen-by-screen scan
after a reload never will. Probe it on purpose: trigger a toast, switch, read.

# Reuse

- Testing dispatch on a task with a fresh `[CONFIDENCE] parked` comment: check `advance_hold_stage`,
  still run the verification (the evidence is what the human approves on), expect 403 on acceptance.
- UI i18n verification: typed keys + AST scan (see [[jengo-calendar-5684-i18n-en-default-typed-keys-ast-scan-playwright-kit]])
  prove nothing is hardcoded; the catalog-driven scan above proves nothing of the wrong language is on
  screen; a switch-with-open-toast probe covers stored-text state.
