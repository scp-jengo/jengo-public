---
title: ilsedelangerecords-wordpress (JengoWork board 35) — several "review" tasks were never implemented at all
source: task 1297 review session, 2026-09-04
type: pattern
date_integrated: 2026-09-04
tags: [jengowork, review-flow, ilsedelangerecords, no-pr, ground-truth-verification]
relevance_to_jengo: prevents a reviewer from assuming a `review`-status task has real work behind it just because of its status, on a board where that assumption is demonstrably false for multiple sibling tasks
---

# ilsedelangerecords-wordpress board 35: several "review" tasks were never implemented

## Core claim

Task 1297 ("Fase 3: STM-meertaligheid NL/EN/DE + DE/NL-songvariant-koppeling") sat in
`review` status with an empty comment thread. Unlike the already-documented pattern in
[[ilsedelangerecords-no-pr-ftp-deploy-git-drift-1336]] (where work was genuinely done but
only lives on the FTP-deployed server, invisible to git), this task had **zero
implementation anywhere** — not in git, not on the live deployed site, no PR ever (this
repo has had exactly zero PRs across its whole history), no worktree/branch reference.

## Verification performed (all three ground-truth layers came back negative)

1. **Git**: `git log --oneline` shows 9 commits total, none mentioning STM, translation,
   or `variant_of`. Repo-wide grep for `variant_of|STM|taalbadge|multilingual|meertalig`
   only matched `PLAN.md`/`README.md` (the plan itself, not an implementation) and one
   unrelated JS function name collision.
2. **Live site**: `curl -H "Host: ilse.example.com" http://<hosting-ip>/wp-json/`
   (the correct Host-header+IP technique from the drift-doc above) lists only
   `oembed/1.0, idr/v1, wp/v2, wp-site-health/v1, wp-block-editor/v1, wp-abilities/v1` —
   no STM REST namespace. The homepage HTML has `<html lang="nl-NL">` hardcoded, no
   language switcher markup anywhere.
3. **Data model**: `idr-discography.php` only registers `_idr_language`/`_idr_has_lyrics`
   post meta on `idr_song` — no `_idr_variant_of` field exists. The theme's
   `single-idr_song.php` only renders a static language badge (`<span class="badge">EN</span>`
   style), never a cross-link to a sibling-language variant.

## The wider pattern: this whole board has a batch of never-started "review" tasks

Listing every task on list 35 by status at review time showed **10 tasks sitting in
`review`** simultaneously, several with zero comments each: 1291, 1292, 1293, 1297, 1337,
1338, 1339, 1340, plus two ("1405 ... — GEDAAN", "1296 ... — GEDAAN") whose titles are
explicitly marked done and whose corresponding git commits DO exist
(`955e12e`/`98d68f4` etc). The non-GEDAAN-titled tasks in that list (1291-1293, 1297,
1337-1340) map to PLAN.md phases/features with **no corresponding git history or live
evidence** — this reads as a batch task-creation event (likely mirroring PLAN.md's phase
table into individual tasks) that defaulted every created task straight into `review`
status instead of `backlog`/`todo`, rather than 8 independent instances of "work was done
but not reported."

## Implication for review sessions on this board

Do not treat `review` status + a plausible-sounding phase-shaped title as evidence that
work happened, even before checking comments. For this specific board, run the same
three-layer ground-truth check (git log/grep, live site via the documented Host-header
technique, PR count) BEFORE assuming a no-comment review task is a stalled report rather
than a task that was never started. When all three come back empty and the repo has zero
PRs ever, the correct disposition is `todo` (not `feedback`/`needs input` — there's no
prior work to react to, it's a fresh implementation task) with one comment stating exactly
what was checked and found absent.

## Cross-references

- [[ilsedelangerecords-no-pr-ftp-deploy-git-drift-1336]] — the sibling failure mode on the
  same project (work WAS done, only visible via FTP/live-site, not git) — the two patterns
  can be confused for each other; both require the same three-layer ground-truth check to
  tell apart, they just resolve to opposite actions.
- Review checklist's `NO-PR-LINK BUT DESCRIPTION CLAIMS COMPLETION` branch — this is the
  no-claim variant: the description here never asserted completion, it's just a phase
  description, which is what makes "sitting in review with zero comments" itself the
  anomaly worth investigating rather than the description's wording.

## Actionable takeaway

On future review dispatches for this board (35), check sibling task titles/statuses first
(`GET /list/35/task`) — a cluster of same-batch `review`-status tasks with no comments and
no "GEDAAN" marker in the title is a strong prior that they were bulk-created directly into
`review`, not that a review is overdue on completed work.

## Update 2026-09-04 (task 1337, "Artist-pagina's met gegroepeerde discografie") — the batch list was NOT all-or-nothing

This doc's own listing above named 1337 alongside 1291-1293/1297/1338-1340 as one of the
"never-started" batch. That grouping was an *inference from the batch-creation pattern*,
not an independent per-task verification — and for 1337 specifically it was wrong. By the
time 1337 came up for its own review (hours after the 1297 write-up above), its
description had gained an explicit `GEDAAN 03-09: ...` prefix naming two check URLs
(`/artist/ilse-delange/` and `/artist/tcl-info/`) — i.e. an implementer session had since
done the work and edited the description (never posted a comment) exactly like the
already-documented [[ilsedelangerecords-no-pr-ftp-deploy-git-drift-1336]] pattern, not the
never-started pattern this doc otherwise describes.

Verification: git already had it uncommitted-drift-free (commit `095495e`, 2026-09-03,
`git status` clean and up to date with `origin/main` — no FTP/git divergence this time,
same as the 1335 update further up that chain) — its own commit message
("artist-paginas met per sectie gegroepeerde discografie + songslijst, gastbijdragen als
kaartgrid") matches the task's title and description almost verbatim. Live-fetching both
named URLs via the documented Host-header+IP technique confirmed the exact section
structure/order the task describes (Album/Singles/Live/Other artist/Various artist for
Ilse; TCL album/singles/other/various for TCL), each section merging releases +
guest-appearance posts into one card grid, followed by a Songs & lyrics list and an
archive-text block with gallery — genuinely live, not just present in a stale git commit.

**Lesson**: a "batch of tasks share one bulk-creation event" finding is a *prior*, not a
verdict, for every individual task in that batch — some can still have been picked up and
completed by a session in between, especially once the description itself picks up a
`GEDAAN <date>` marker. Always re-run the three-layer ground-truth check per-task at
review time rather than inheriting an earlier sibling-task write-up's classification of
the same task, even one written the same day.

## Update 2026-09-04 (task 1292, "Contributie-workflow: frontend-formulier + proposal-moderatiewachtrij") — batch classification confirmed, not an exception this time

Re-ran the full three-layer check independently rather than inheriting this doc's own
batch listing above. All three came back negative, same as 1297: `git log` (9 commits,
none touching a proposal/contribution feature — confirmed via grep for
`proposal|contributie|moderat|honeypot|rate.?limit`, zero hits outside PLAN.md itself);
live REST API (`wp-json/wp/v2/types` lists only `idr_release/idr_song/idr_artist/
idr_appearance/idr_page` — no `idr_proposal` or equivalent CPT registered anywhere); a
live release page's HTML (no contribution form markup at all). `gh pr list --state all`
on the repo returns zero PRs, still. Description carries no `GEDAAN` marker, unlike 1337.
Moved to `todo`. This confirms the batch-inference held for this specific task — a data
point in the other direction from the 1337 exception above, underscoring that both
outcomes are real possibilities within the same named batch and per-task verification is
what actually decides it, not which outcome happened most recently.

## Update 2026-09-04 (task 1293, "Hosting & deploy: testomgeving LIVE, go-live-draaiboek open") — a third outcome: real progress, genuinely blocked on a human-gated tail

Unlike 1337 (fully done) and 1292 (never started), 1293 is an infra/ops status task with
no PR and no single pass/fail state — the same three-layer ground-truth check produced a
mixed result, and the correct disposition was neither `todo` nor `testing` but
`needs input`.

Verification performed: live curl with the documented Host-header+IP technique against
`test.ilsedelangerecords.nl` confirmed the domain now resolves to <hosting-ip> (the
A-record, described in the task as still-pending, was actually already done) and serves
the live WordPress site; the STM REST namespace (`stm/v1`) is present, confirming task
1297's plugin deploy reached this same server; a repo grep found the legacy-URL 301
redirect logic (`add_action('template_redirect', ...)`, `wp_redirect(..., 301)`) already
built into `idr-discography.php` and live on this server, ready to fire the moment the
production domain points here. Two items are still genuinely open: an HTTPS handshake
against `test.ilsedelangerecords.nl` fails outright (`SEC_E_WRONG_PRINCIPAL` — no
Let's-Encrypt cert issued for that hostname yet), and the production domain
`ilsedelangerecords.nl` itself still serves the old legacy Astro SPA, unchanged.

**New reusable finding**: the vault has FTP, MySQL and WP-admin
credentials for this hosting account but no DirectAdmin/hosting-panel login — so SSL/LE
activation cannot be attempted autonomously even though it's a routine, low-risk action in
principle (unlike the DNS cutover, which is a deliberate PLAN.md-gated go/no-go). Before
concluding "needs a support ticket" on any hosting task, check specifically for a
panel-level credential (compare against sibling projects that DO have one, e.g. the
other the hosting provider hosting packages) rather than assuming FTP+DB+wp-admin is the
complete credential set for a hosting account.

**Lesson**: this board's `review`-status tasks don't reduce to a binary
never-started/already-done classification — an ops/infra task with a real, partially-
completed multi-step deliverable and a genuine human-gated remainder (missing
credentials, a deliberate go-live decision) is a third, equally valid outcome of the same
three-layer check, and its correct terminal status is `needs input`, not a forced
`todo`/`testing` pick.
