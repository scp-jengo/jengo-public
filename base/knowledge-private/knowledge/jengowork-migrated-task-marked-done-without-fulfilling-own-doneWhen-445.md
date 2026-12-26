---
title: A ClickUp task can be marked "done" without ever satisfying its own written Done-when — migration to JengoWork resurfaces the gap as "review"
source: JengoWork task 445 review
type: pattern
date_integrated: 2026-08-16
tags: [jengowork, clickup-migration, review-protocol, non-code-task, needs-input, real-world-action]
relevance_to_jengo: New failure mode for the review protocol, distinct from every existing "PR-claims-done-but-isn't" check — this is a non-code, real-world-action task where the artifact the task itself requires (an outcome comment) never existed on either side of the migration.
---

# Migrated ClickUp task marked "done" with its own explicit Done-when never fulfilled

## Core claim

JengoWork task 445 ("Demo geven aan de klant (29-07 09:00) en vervolgafspraken vastleggen",
board 8) was migrated from ClickUp task `869eappn7`. Its Done-when is explicit and
unambiguous: *"Demo gegeven en de uitkomst (afspraken, prijsrichting, kennisbank-middag
datum, openstaande wensen van de klant) als comment op deze taak staat."* — i.e. the task is
only done once a specific real-world outcome is recorded as a comment.

The original ClickUp task was marked **`done`** (`date_done` ≈ 2026-08-08) despite:
- The only comment on the ClickUp task being the pre-demo tech-readiness note (posted
  the day before the scheduled demo, 2026-07-28/29) — not an outcome.
- No second comment, no outcome, ever posted — checked via `GET /task/869eappn7/comment`
  directly against the ClickUp API, not inferred from status.
- The scheduled demo date (2026-07-29) being over a week before the task was marked done,
  and over 2.5 weeks before this review (2026-08-16).

Migration carried the task into JengoWork at `review` status with the same single
pre-demo comment. This is **not** a stale-race or an already-actuated-verdict case (no
prior JengoWork-side agent comment exists) — it is the ClickUp-side "done" status itself
being wrong relative to the task's own written acceptance criterion.

## Why this is a distinct failure mode

Every existing "claims done but isn't" check in the review protocol
(`review-task-claims-already-fixed-but-pr-unlinked-in-comments.md`,
`qa-charter-task-no-pr-verify-forward.md`, the "already-shipped titles need live
verification" memory pattern) is keyed to **code tasks**: a PR, a commit, a diff to
verify against. This task has none of those — it is a **real-world action task** (a human
gives a live demo and negotiates an outcome) where "done" was almost certainly set by
the owner from memory/intent ("I did the demo, moving on") without re-reading the task's
own explicit Done-when text requiring the outcome to be *written down*. The deliverable
and the verification artifact are the same thing (a comment) — there is no code to
diff-check independently, so a status flip is the only signal, and it was wrong.

## Resolution applied

Did not re-implement anything (nothing to implement), did not treat the single existing
comment as satisfying the criterion, and did not silently trust the inherited `done`
status. Posted one comment naming the gap precisely (what's missing, both timestamps) and
moved the JengoWork task to **`needs input`** (this board's status for human-blocked,
non-agent-doable work — distinct from `review`/`feedback`, which are code-review states).
`needs input` is confirmed present in this board's status set (`GET /list/8`) and NOT
one of the four blocked-for-agents statuses (`testing`/`acceptance`/`done`/`closed`) —
the PUT succeeded with no `err` key.

## Generalized rule for future review sessions

When a task's Done-when is itself "post outcome X as a comment on this task" (common for
demo/meeting/negotiation tasks with no code deliverable), a `done`/`testing`/`review`
status inherited from a migration or an old tracker is **not evidence the artifact
exists** — fetch the comment thread and check for the literal artifact the Done-when
names, independent of status. If it's absent, the task is not done regardless of what any
status field says, and — because giving a demo/negotiating a real client is not
agent-doable — the correct destination is a human-input status, not a bounce to `todo`
(there's no code to fix) and not a silent re-confirmation of the wrong status.


Notable operational detail for future tickets in this cluster: the client demo was hosted under
a shared domain that also serves unrelated projects, not a product-branded one (shared/reused
hosting infra across otherwise-unrelated client projects). Check which project a demo URL
belongs to before assuming from the domain alone.

## Connections

- `jengowork-coaching-platform-board8-coachingplatform-repo-mapping.md` — same client,
  same repo family, board mapping.
- `jengowork-testing-status-server-blocked-review-is-ceiling.md` — the `needs input`
  status used here is a *different* lane than the review-ceiling `feedback`/`review`
  pair that doc covers; it's for human-blocked non-code work, not implementer feedback.
- `feedback-memory-shipped-titles-need-live-verification.md` — same underlying lesson
  ("done"/"shipped" claims predate actual verification) applied here to a non-code task
  and to an upstream tracker's own status field rather than to a memory file.
