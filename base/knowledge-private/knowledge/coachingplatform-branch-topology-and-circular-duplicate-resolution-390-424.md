# coachingplatform: 3-way diverged branch topology + circular duplicate-resolution replies

**Confirmed:** 2026-08-22, JengoWork task 390 (board 8, coachingplatform), PR #16.

## Branch topology trap

coachingplatform has THREE branches that matter, not two:
- `main` — most PRs merge here directly (confirmed via `gh pr list --state merged`: ~9 of the
  last 10 merges targeted `main`, not `develop`).
- `develop` — a strict superset of `main` (`git merge-base main develop == main`'s HEAD), ahead
  by a cluster of multi-chat/agenda-link/disclaimer-config commits. One open PR (#15) currently
  targets it.
- `feat/edino-demo-tenant` (PR #9) — a SEPARATELY DIVERGED branch, neither ancestor nor
  descendant of `develop` (`git merge-base --is-ancestor` returns false both directions). It has
  its own feature set (courses/LMS, kennisbank-folders, onboarding-categorieën, i18n admin
  screens) that `develop` lacks, and vice versa `develop` has multi-chat/agenda features
  `feat/edino-demo-tenant` lacks.

Multiple task technical-notes sections (390, and its duplicate 424) say "branch
`feat/edino-demo-tenant`, main is verouderd/single-tenant" — this was true when originally
written (main lacked `TenantDbFactory`/multi-tenant support), but by 2026-08-22 **both `main`
and `develop` already have full multi-tenant support AND the kennisbank chunk model**
(`KennisChunker`, `KennisbankEndpoints`, `Kennisbank.cs`) — `git ls-tree -r origin/develop` and
`origin/main` both list them. The "base on feat/edino-demo-tenant" instruction had gone stale.

**Rule:** before trusting a task's named base branch for this repo, run
`git ls-tree -r origin/<branch> --name-only | grep <the files the task needs>` against all
three candidate branches, not just the one named in the task. If a file the task depends on
already exists on `main`/`develop`, prefer `develop` (freshest, avoids the still-open/CONFLICTING
PR #9's merge risk) unless the task specifically needs something only `feat/edino-demo-tenant`
has (courses, folders, onboarding werkvormen, i18n admin — see sibling worktree-pool entries for
task 452/453/457/458/386/423, which correctly worktreed off `feat/edino-demo-tenant` and pushed
straight onto PR #9 because the touched files genuinely only exist there).

## Circular duplicate-resolution replies don't break the tie — implement anyway

Task 390 and its duplicate 424 both got a prior agent's diagnosis comment (```same spec, needed
from the owner: close one as duplicate or split scope explicitly```) and were both set to
`needs input` — but the actual status PUT never actuated on either (both sat at `todo`). the owner
then replied to BOTH tickets with near-identical, symmetric, non-committal text:
- On 390: "wacht tot die taak af is en dan kijken we of deze ook is afgerond" (wait for the
  other, then check if this one is also done).
- On 424: "wachten tot de andere taak af is daarna kijken we naar deze" (wait for the other,
  then look at this one).

Neither reply names which ticket goes first — read literally, each says to wait for the OTHER.
This is not a real instruction to freeze both forever; it reads as the owner not having tracked
which ticket was which when replying to two near-identical asks. Correct handling (used here):
pick whichever ticket carries the fuller spec/DoD list (per the sibling's own diagnosis
comment — usually the one with the complete Done-when checklist) and implement there, then
update the sibling with a `blocked` status pointing at the resulting PR. This is literally what
the owner's phrasing asks for on both sides ("once one is done, we'll check the other").

Confirmed independently by a second, concurrently-dispatched session: while this session
implemented 390 and opened PR #16, another session was independently dispatched to 424 minutes
later, found PR #16 already open, correctly avoided a second colliding embeddings pipeline, and
set 424 to `blocked` referencing PR #16 — arriving at the same resolution without coordination.
Two agents converging on the same non-obvious call from ambiguous human replies is a good sign
the read was right, not a coincidence to second-guess.

**Rule:** a duplicate-ticket pair where the human's reply is genuinely symmetric/circular
("wait for the other") on both sides is not a deadlock — treat it as approval to implement on
the fuller-spec ticket and flag the other `blocked` pointing at the resulting PR.

Related: [[duplicate-ticket-cross-tracker-sibling-task-needs-input-not-propagated]],
[[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]]
