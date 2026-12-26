# Multi-task bundled PR: closing session updates only one sibling task's ClickUp state

## Pattern
A single PR can bundle two or more ClickUp/JengoWork task IDs in its title (e.g.
`[968][969]`) when they share one implementation unit (here: a generic embed.js widget
[968] plus the WordPress plugin wrapper around it [969]). When a later session merges
that PR — e.g. to resolve a develop-branch conflict that appeared after the PR sat open
for a while — it naturally centers its verification and ClickUp write-back on whichever
task it was dispatched for. Nothing forces it to also touch the OTHER task ID named in
the same PR title, so that sibling task's ClickUp state (comment history + status) is
left exactly as it was before the merge, even though the merge fully delivered that
sibling's Done-when criteria too.

## Confirmed occurrence (2026-08-31, coachingplatform, JengoWork board 8)
Task 968 ("Generieke embeddable chat-widget") had a favorable review comment ("code is
correct, matches all 4 Done-when bullets") but sat at `todo` because PR #27 — titled
`[968][969]` — was still open with `mergeable: CONFLICTING` after a sibling PR (#26)
landed in develop first. A concurrently dispatched session (working task 969) merged
develop into the PR branch, resolved the conflict, rebuilt, verified, merged the PR, and
posted a consolidating comment + status change **only on task 969** (moved to
`needs input`, correctly, since 969 also required a live WordPress migration outside
agent authority). Task 968 was left with zero new comments and status still `todo`,
even though its own Done-when list was fully satisfied by the exact same merge commit.

## Detection
When step 0's PR search finds an open OR just-merged PR whose title contains a
`[bracket-list]` with more than one task ID, and only ONE of those IDs is the task you
were dispatched for: after confirming the merge, explicitly fetch each OTHER bracketed
task ID and check whether its own ClickUp state (comments + status) already reflects
the merge. If it doesn't, that task needs its own reconciliation — same merged code,
independently verified against ITS OWN Done-when list, not a copy-paste of the sibling's
conclusion (the two tasks can route to different final statuses, as happened here: 968
→ `testing`, 969 → `needs input`, off the identical merge commit).

## How to apply
Treat a bracketed multi-ID PR title as a checklist, not just a PR-search hit. Reconciling
one sibling task's ClickUp state is not evidence the others were reconciled too — verify
and write back to every bracketed ID independently before considering the group closed.

## Update 2026-09-30 (confirmed a second time, jengo-agi task 4526, PR #239)
Same pattern, different bracket shape: PR #239's title was `security: build-log path
traversal, auth allow-list prefix, git command injection [4524/4525/4526]` - one bracket
holding all three IDs slash-separated, not one bracket per ID as in the original 968/969
case, and the branch name (`fix/4524-4525-4526-security-hardening`) used dashes instead of
brackets at all. Detection generalizes fine either way - what matters is scanning the PR
title/branch name for ANY multi-ID grouping, not a specific bracket syntax.

This instance also had an extra wrinkle worth noting: task 4524 already had its OWN
round-1 review on this same PR (found a gap, the gap was fixed by a follow-up commit,
implementer posted a "gap closed" comment) - but that round-1 reviewer never advanced
4524's status off `review`, and never touched 4525/4526 at all (they hadn't been
reviewed yet by anyone). Dispatched for 4526's review, reviewing the whole diff once
(build+test+live logic trace against all 26 allow-list entries) covered all three
tasks' Done-when lists in the same pass, since all three fixes shared one commit. Merged
once, then wrote back independently to all three tasks (4524 -> testing with a
round-2-confirmation comment referencing the round-1 gap being closed; 4525 -> testing,
first review of that task; 4526 -> testing, the task actually dispatched). Each got its
own comment naming what was verified for ITS OWN Done-when list, not a copy-paste
"see task X" pointer - confirms the original doc's closing guidance held up under a
messier real case (mixed review history across the three siblings, not all starting from
a clean "nobody reviewed yet" state).
