---
title: Write on a per-task episodic file silently overwrites a prior round's entry
source: task 869egbvqp round 3 (a client-platform, PR #1098), 2026-08-17
type: pattern
date_integrated: 2026-08-17
tags: [self-improvement, episodic, destructive-write, jengo-integration]
relevance_to_jengo: Prevents the next multi-round task from losing an earlier round's episodic trajectory to a same-session Write.
---

# Write on a per-task episodic file silently overwrites a prior round's entry

## Core Claims

1. Episodic trajectory files are named per-task-per-date (`episodic/YYYY-MM-DD-<taskId>-sequence.md`).
   A task that cycles through multiple review rounds (CHANGES REQUESTED → todo → fix → review,
   repeated) is dispatched to the SAME filename each round, on the same calendar day, because the
   task ID and date don't change between rounds.
2. Unlike `AGENT_PROGRESS.md` (which the orchestration prompt explicitly warns about, with a named
   DESTRUCTIVE-OVERWRITE WARNING instructing Read-then-Edit-append, never Write), no equivalent
   warning exists for episodic files in the harness prompt or in `jengo-integration.md` at the time
   of this incident.
3. The `Write` tool's own stated contract — "overwriting an existing file you haven't Read will
   fail" — did NOT fire for this file. A round-3 session wrote fresh episodic content to a filename
   that already held a real round-2 entry (concrete sequence steps, a key decision, reuse notes)
   from an earlier same-day session; the write succeeded, and the round-2 content was gone from the
   working tree at that point, recoverable only via `git show <prior-commit>:<path>`.
4. Caught in-session because the resulting commit's diffstat looked wrong for a "new file":
   `1 file changed, 75 insertions(+), 57 deletions(-)` — a genuinely new file cannot have
   deletions. That diffstat is the actual detection signal, not the `Write` tool's guard.

## Key Concepts

- **Per-task-dated filename ≠ per-session filename.** The naming convention (date + task ID) is
  meant to group a task's episodic history, not to give each session a fresh, guaranteed-unique
  path — multiple sessions on the same task, same day, collide on the exact same filename.
- **Diffstat-as-tripwire**: for any file a session believes it is creating fresh, a post-commit
  `git show --stat HEAD` (or pre-commit `git diff --cached --stat`) showing non-zero deletions is
  proof the file already existed and was overwritten, regardless of what the `Write` tool itself
  reported.

## Implications for Jengo

- Before `Write`-ing any episodic entry, `git log --oneline -- <path>` (or `Glob` for the exact
  filename) to check for existing history. If found, `Read` it first, then either append a new
  `## Round N` / `---` separated section (matching the `## Update YYYY-MM-DD` trailer convention
  already used in knowledge docs — see `a client-homepage-2026-08-10-review-batch-and-dual-render-sync.md`
  for the pattern) or use `Edit`. Never a bare `Write` on a path that might already have content.
- This generalizes beyond episodic files: ANY per-task or per-date file convention (episodic
  trajectories, session-scoped scratch logs, per-task progress notes outside the already-covered
  `AGENT_PROGRESS.md` case) carries the same risk whenever a task can be dispatched more than once
  on the same calendar day — which multi-round review cycles guarantee will happen.
- If a Write already clobbered prior content: `git show <parent-commit>:<path>` recovers it exactly
  (git never lost the data, only the working tree did). Fix is a follow-up commit that merges both
  entries, not a force-push or history rewrite — this repo is a shared clone other sessions may also
  be reading.

## Connections to Existing Knowledge

- Same root failure class as the `AGENT_PROGRESS.md` DESTRUCTIVE-OVERWRITE WARNING already baked
  into the orchestration prompt, and as `shared-repo-append-races-concurrent-full-file-rewrite.md`'s
  diffstat-as-tripwire technique (there: a concurrent rewrite raced an append; here: a bare Write
  raced nothing external, the mistake was self-contained, but the detection method — abnormal
  deletion count in the diffstat — is identical).
- See also [[a client-about-contact-flat-pages-869egbvqp-pr1098-review]] for the task this occurred on.

## Actionable Takeaways

- Add a Glob/`git log`-based existence check as a standing habit before any `Write` to a per-task
  or per-date-namespaced file, not just `AGENT_PROGRESS.md`.
- Treat any unexpected deletion count in a diffstat for a file you believe is new as a hard stop —
  investigate before pushing, recover via `git show <parent>:<path>` if needed.

## Update 2026-08-18 — confirmed recurrence, same task ID, round 5

This exact trap fired AGAIN two rounds later, on the identical task (869egbvqp round 5, PR #1110)
— despite this doc already existing and being cited by name in `jengo-integration.md`'s Phase 7
wall-of-text. The pre-`Write` Glob/`git log` check described above was skipped again; the only
thing that caught it was the same diffstat tripwire (`git status --porcelain` showing `M` instead
of `??` right before commit). Passive documentation alone is not sufficient — the check needs to
be an actual step taken, not just a warning read. Two confirmed occurrences on the same task ID is
past the "don't codify from a single observation" Kaizen threshold: treat "run `git status
--porcelain -- <path>` immediately after any episodic `Write`, before staging" as a mandatory
mechanical step for Step F of the orchestration final-step protocol, not optional hygiene.

## Update 2026-08-20 — third confirmed occurrence, different task, caught only AFTER push

Fired a third time on task 869em6p64 (a client Insights, unrelated to the 869egbvqp cluster above —
confirms this is a general per-task/per-date path hazard, not specific to one task's repeat
dispatches). This occurrence was caught even later than the prior two: not before commit, and not
even before push — the tripwire only appeared in `git commit`'s own summary line ("77 deletions")
*after* `git push` had already completed. The mechanical fix worked exactly as designed even at
that late stage: `git log --oneline -- <path>` found the clobbered commit, `git show
<priorCommit>:<path>` recovered its full content, both rounds were merged into one file (a `##
Round 1` / `## Round 2` split, since the two sessions covered genuinely different sub-problems on
the same task), and a normal follow-up commit + push closed it — no force-push, no data loss,
remote history stays linear and honest. Confirms the recovery mechanism is safe to rely on even
when the destructive write has already been pushed, which matters because the pre-emptive Glob/
`git log` check keeps getting skipped in practice across three separate real occurrences now —
the diffstat-after-the-fact catch (checked at ANY point: pre-commit, post-commit, or even
post-push) is the recovery net actually doing the work, not the upfront prevention step.

## Update 2026-09-04 — fourth confirmed occurrence, AND a same-session repeat of the exact mistake

Fired a fourth time on task 1342 (coachingplatform), and in an unusually sharp form: this specific
knowledge doc's own "Round 2" meta-note (added by a PRIOR session on the SAME task, warning about
exactly this trap) was sitting inside the file's own content at the moment a `Write` call clobbered
it — the warning text being destroyed did not stop the destruction. The Glob/`git log` pre-check
was skipped again, exactly as in all three prior occurrences. Caught via `git log --oneline --
<path>` run immediately AFTER `git push` (the third occurrence's recovery pattern), which surfaced
three prior commits at that path; recovered by reconstructing the full three-round file from
`git show <pre-overwrite-commit>:<path>`.

This is now past a second threshold: not just "the same trap recurs across different tasks despite
being documented," but "the same session, on the same task, having just read the prior round's own
warning about this exact mistake seconds earlier, made it anyway." This confirms the actionable
takeaway from the 2026-08-18 update even more strongly: a warning legible in the file's own current
content is not a functioning guard — only an executed command is. Treat any Write to a path matching
`episodic/*-sequence.md`, or any other per-task/per-date filename convention, as requiring the
`git log --oneline -- <path>` check to be run and its OUTPUT inspected as a distinct tool call before
the Write — not "I recall this file might have history," which is exactly the failure mode here.

## Update 2026-09-09 — fifth confirmed occurrence, review-fix round on a task's own first-implementation episodic file

Fired a fifth time on task 2990 (jengo-cloud-workspace, PR #23): the ORIGINAL implementation
session had already written `episodic/2026-09-09-2990-sequence.md` when it first opened the PR;
a later same-day session doing the review-requested cmd.exe-injection fix `Write`-clobbered it
with only its own round's content, again skipping the Glob/`git log --oneline -- <path>` pre-check
this doc has recommended since 2026-08-17. Caught this time at the earliest point yet — the
`git commit` summary line itself (`59 insertions, 44 deletions` for a file the session believed
was untouched) — but still only via the diffstat tripwire, not the pre-check. Recovered the usual
way (`git show <pre-overwrite-commit>:<path>`, merged into `## Round 1` / `## Round 2`, pushed as
a follow-up commit). Fifth occurrence across five different tasks/sessions is strong confirmation
the upfront prevention step will keep being skipped regardless of how many times it's documented —
the diffstat-tripwire recovery step is the part actually worth relying on, and should be treated as
mandatory (check the insertion/deletion counts of ANY commit touching an `episodic/*.md` path,
every time, not as a fallback for when the pre-check happens to be remembered).
