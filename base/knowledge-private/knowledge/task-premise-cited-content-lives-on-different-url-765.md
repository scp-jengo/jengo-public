---
title: A task's own cited example content can live on a different URL than the one it names — verify before fabricating
source: JengoWork task 765 (board 1, a client project.com), TODO implementation session, 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [wordpress, seo, schema-org, content-verification, a client project.com, deploy-drift]
relevance_to_jengo: a new, reusable failure mode distinct from the existing "task ID undercounts SEO conflict sources" pattern — here the task's own factual premise about WHERE content lives was wrong, and blindly trusting it would have led to fabricating course/product copy that doesn't exist.
---

# Task's cited example content lived elsewhere (task 765)

## Core Claims

1. Task 765 asked to fix `/trainings/` (missing meta description, no Course schema),
   describing it as "the page listing concrete trainings (Cursor, Claude Code, React)".
   Live inspection (`curl`, WP REST API `content.rendered`) showed the page's own
   `post_content` was **completely empty** — no trainings, no text, nothing. The
   task's own framing of what was already on the page was factually wrong.
2. The cited trainings (Cursor, Claude Code) were real, but lived on THREE separate,
   already-published pieces of content elsewhere on the same site: the "Digital
   Technology" `program` CPT post, a standalone "AI and Technology Training" page, and
   a standalone "Claude Code & Cursor Coaching for Dutch Teams" page (published under
   a different task, 734, targeting an unrelated SEO keyword goal). "React" turned out
   to only be a passing mention in a team member's bio blurb on the homepage, not a
   real, distinct course offering anywhere — so no "React course" was fabricated.
3. Resolution: rather than either (a) blindly writing new "Cursor training" / "Claude
   Code training" / "React training" course copy to match the task's framing, which
   would be inventing marketing claims about a real nonprofit's actual course catalog
   with no evidence behind them, or (b) bouncing to `needs input` on a premise
   mismatch alone, the fix rendered the THREE real offerings that do exist as content
   on the empty page, with a meta description and Course JSON-LD built from their real
   titles/excerpts — genuinely fixing the reported symptom (empty page, no schema)
   without fabricating anything.

## Key Concepts

- **A task's own narrative framing ("the page listing X, Y, Z") is a claim about
  reality, not reality itself** — same epistemic status as a task's claimed "N-way
  conflict" count (see `a client project-og-tag-conflict-731-yoast-presenters.md`), just
  a different axis: that pattern is about undercounting SOURCES of a conflict; this
  one is about MISLOCATING content entirely. Both are solved the same way: an
  independent live check (`curl`, WP REST `content.rendered`/`excerpt.rendered`) before
  trusting the task's own description of current state.
- **When cited example content doesn't match the named URL, search the surrounding
  site for it before deciding it doesn't exist.** It's cheap: WP REST `/wp/v2/pages`,
  `/wp/v2/<cpt>`, and a sibling-task search on the same board (grep task titles/
  descriptions for the same distinctive nouns) usually surfaces it, since related
  content-marketing tasks on the same site tend to cluster (task 734's coaching page
  existed specifically because of the same underlying "capture Cursor/Claude Code
  search demand" business goal task 765 was implicitly drawing on).
- **Don't fabricate structured-data claims to match a task's premise.** Schema.org
  markup that doesn't correspond to real, visible page content is a known bad
  practice (Google explicitly discourages it) and is also just making something up
  about a real organization's real course catalog. If genuinely no real content
  exists anywhere to ground the requested schema, that's a `needs input` case, not
  a "write plausible-sounding course copy" case — this task avoided the fork
  entirely by finding the real content already existed under different URLs.

## Architecture / Mechanism (deploy-drift-preserving live merge)

This repo (`owner/a client project-theme`) has known live/git deploy drift
(task 731's OG/Twitter presenter-removal fix, a legacy SMTP config block) that was
only ever FTP-deployed, never committed. Overwriting the live `functions.php` with
the git-committed version would have silently reverted that drift. Technique used:
1. `git diff origin/master -- functions.php` on the local commit to isolate exactly
   the new lines being added (a pure insertion, verified via `wc -l` line count).
2. FTP-download the LIVE `functions.php`, locate the same anchor comment
   (`* Include Contact Form Handler`) that exists in both versions.
3. Splice the isolated new-lines block into the live file at that anchor, writing
   with `newline=''` in Python to preserve the live file's original LF line endings
   (a default-mode `open(..., 'w')` on Windows silently converts to CRLF, which would
   make every single line show as changed in a sanity diff even though only additive
   lines were inserted — caught by re-running the diff and seeing "760 removed / 933
   added" instead of the expected "0 removed / 173 added").
4. Back up the live file under a task-ID-stamped filename before overwriting, then
   upload the merged result. `php -l` + a live re-fetch confirmed correctness with
   zero regression to the pre-existing drift content.

## Connections to Existing Knowledge

- `a client project-og-tag-conflict-731-yoast-presenters.md` — same site, same drift
  problem space, same Yoast 25.4 presenter-removal mechanism (this task confirmed it
  also works for `Meta_Description_Presenter`, not just the OG/Twitter presenters).
- `stale-comment-claiming-shared-content-locates-missing-wiring.md` — a sibling
  pattern: a stale claim ("already used elsewhere") pointed at real but disconnected
  code; here a stale/wrong claim ("this page already lists X") pointed at real but
  disconnected CONTENT living on other pages of the same site.

## Update 2026-08-27 (REVIEW session)

PR #3 was reviewed, a merge conflict against sibling task 731's already-merged PR was
resolved (functions.php auto-merged clean; only AGENT_PROGRESS.md needed manual resolution),
and a real bug was found and fixed before merge: the Course JSON-LD's `name`/`description`
fields carried literal, undecoded HTML entities (`&#038;`, `&hellip;`) from
`get_the_title()`/`wp_trim_words()`, invisible on the rendered page but garbled for any
JSON-LD/AI consumer. See `[[wordpress-jsonld-html-entity-leak-not-html-parsed-765]]` for the
full pattern. Fixed, deployed live via the same splice-at-anchor FTP technique documented
above, verified via a live JSON-LD parse, PR merged, task moved to testing.

## Actionable Takeaways

- Before implementing any SEO/content task on a WordPress site, independently verify
  the task's own factual claims about current page content via `content.rendered`/
  live curl — not just the claimed defect (missing tag, wrong schema), but also any
  claimed EXISTING content the task cites as already present.
- If cited example content is missing from the named URL, search the same site
  (REST API across post types, sibling tasks on the same board) before concluding it
  doesn't exist anywhere — it's often real content published under a different task
  for a different, related keyword-targeting goal.
- When merging new code into a live file known to have uncommitted deploy drift,
  isolate the new lines via `git diff`, splice at a shared anchor point, and always
  write with newline-preserving mode — a silent CRLF conversion makes a purely
  additive change look like a full-file rewrite in any sanity diff.
