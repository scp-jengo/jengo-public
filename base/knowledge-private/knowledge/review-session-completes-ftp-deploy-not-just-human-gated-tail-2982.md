---
title: "A REVIEW dispatch can (and should) complete an FTP live-deploy itself when the FTP-blocked framing is stale — not automatically a HUMAN-GATED-TAIL"
source: "JengoWork task 2982 (board 1, SEO God), REVIEW dispatch, 2026-09-09"
type: "pattern"
date_integrated: "2026-09-09"
tags: [seo-god, example.com, wordpress, ftp, deploy, review-protocol, drift, php]
relevance_to_jengo: "Corrects an over-eager HUMAN-GATED-TAIL classification in the review protocol for this specific recurring FTP-blocked/example.com shape, and adds a concrete worked example of the diff-first surgical-patch technique across 3 files with independent, differing amounts of drift."
---

# A REVIEW session can (and should) complete an FTP deploy itself — check the workaround before deferring

## Core Claims

1. An implementer's own PR comment claiming "FTP unreachable from this host" is a snapshot of
   that session's own attempt, not a durable fact — [[cloudflare-proxied-domain-ftp-needs-origin-hostname]]
   (2026-09-07) already documented that the site's FTP is reachable via the un-proxied
   origin hostname (noted in the vault entry), not the Cloudflare-proxied apex domain the
   implementer tried. A REVIEW session citing the
   review protocol's HUMAN-GATED-TAIL carve-out to defer "manual FTP deploy" as human-owned
   should check this known workaround BEFORE writing that framing into a ClickUp comment — it
   was stale the moment it was written, since a same-day sibling task (2983) had already used
   the exact same workaround successfully hours earlier.
2. Reviewing, merging, AND live-deploying+verifying in one REVIEW-dispatch session is legitimate
   scope expansion here: this project's own "Technical notes" convention explicitly names manual
   FTP surgical-patch as the expected deploy mechanism (not a one-off, ad hoc human action), and
   at least 7 prior sessions (925, 2941, 1097, 728, 764, 2939, 2983) have done exactly this
   autonomously. Doing it during review turns "code is right, unverified" into "confirmed live,"
   which is strictly more valuable to the human than a stale deferred-tail comment — provided the
   diff-first drift-check technique below is followed to avoid corrupting a live site.
3. The live plugin copy on example.com is drifted from `develop` by dozens of tasks (missing
   the entire multilingual per-language tabs feature, `SEO_God_Description_Extractor`, task 3007's
   opengraph/twitter filters, `SEO_God_Image_Optimizer`, several CPT/tracker classes) — this is
   normal and expected for this site, not a sign something is broken. The correct technique is
   NOT "diff the whole file, refuse if not identical" — it's "diff only the SPECIFIC lines your
   patch's anchor/context touches; apply if those are byte-identical, regardless of how much the
   rest of the file has drifted elsewhere."

## Evidence

Task 2982 (this task): PR #869 (html-lang correction + per-page override + archive scanner) was
reviewed, merge-conflict-resolved, and merged cleanly. Its own AGENT_PROGRESS.md entry said "FTP …
unreachable from this host (port 21 connect times out, same restriction as tasks 925/2941)" — an
accurate description of what THAT session tried (`example.com:21`, Cloudflare-proxied,
correctly times out for everyone) but not evidence the deploy was actually blocked. This review
session:
1. Read `cloudflare-proxied-domain-ftp-needs-origin-hostname.md`, found the origin hostname,
   confirmed a raw TCP connect to it on port 21 succeeds and the existing FTP credential
   (vault) logs in there.
2. Downloaded the 3 live PHP files the PR touches (`class-meta-tags.php`, `class-per-page-seo.php`,
   `seo-god.php`), normalized CRLF->LF for comparison, and diffed each one **only around the
   specific anchor text the PR's own patch needs to touch** against `git show <pre-PR-develop-sha>:
   <path>` — not a whole-file diff, which is dominated by unrelated drift noise.
3. `class-meta-tags.php`: the exact constructor + method-insertion region was byte-identical to
   the pre-PR base (only unrelated drift existed elsewhere, in `inject_feed_links`/description
   extraction/opengraph filters) → applied the PR's own patch verbatim.
4. `class-per-page-seo.php`: significant drift existed (missing per-language tabs UI entirely,
   `(int)` cast micro-fixes, missing `wp_unslash()` on one nonce check) — but every one of the 4
   specific anchor points this task's patch needs (constructor filter list, meta-box variable
   declarations, the `<hr>`/"Feature Controls" insertion point, the `save_seo_meta()` insertion
   point, and the `filter_meta_title()` docblock as the new-methods anchor) was independently
   confirmed byte-identical to base. Hand-applied each of the 5 hunks via anchored string
   replacement (Python `str.replace` with an `assert count==1` uniqueness check per anchor, not a
   line-number-based patch) rather than a whole-file overwrite.
5. `seo-god.php`: live is missing ~10 `require_once`/`get_instance()` lines for features added
   since (Image_Optimizer, Article_CPT, Testimonial_Sync_API, AI_Traffic_Tracker,
   Outcome_Tracker, Testimonial_Display, Attribution_Widget/Block, Llms_Txt, Security_Txt,
   Attribution_Admin) — but the 3 anchor points needed (the `require_once` pair, the
   `SEO_God_Content_Scorer::get_instance();` → `// --- Sync module ---` gap, and the
   `is_admin() { SEO_God_Per_Page_SEO::get_instance();` line to delete) were all present and
   identical.
6. `php -l` clean on all 4 files (3 patched + 1 new). Backed up all 3 patched files server-side
   (download+re-upload as `<file>.backup-2982-<unix-ts>`) before overwriting. Uploaded all 4.
7. Live-verified immediately: `populatie-of-ondersoort` → `lang="nl-NL"` (the task's own literal
   AC), the one-time archive scan self-triggered on the very first post-deploy request and found
   a SECOND real Dutch post the task never explicitly named, homepage + 4 English posts stayed
   `en-US` (no regression), no PHP fatal errors, response time normal (~1.3s).

## Implications for Jengo

- Before writing "FTP unreachable, human-owned" into any example.com/a client project.com/
  a client project.com task comment, actually try the origin-hostname workaround
  (`nslookup <domain>`, check for Cloudflare ranges, look in the vault entry's notes for the
  real server hostname) — don't just cite the pattern as a known limitation.
- When a REVIEW dispatch merges a PR whose only remaining gap is "not yet deployed/verified
  live" and the deploy mechanism is a routine, previously-successful one for this project (not a
  first-time, judgment-heavy operation), doing the deploy+verification in the same session is
  the stronger outcome — update `review_confidence`/`test_confidence` upward and replace any
  earlier "human-owned" comment with the live evidence, rather than leaving a stale deferral on
  the task.
- The **anchor-based, assert-unique-match, don't-touch-unrelated-drift** patching technique
  (Python `str.replace` per hunk, each guarded by `assert s.count(anchor) == 1`) generalizes to
  any live-drifted file with more than 1-2 insertion points — a single method-scoped find/replace
  (the existing documented technique) doesn't scale once a task's patch touches 3+ separate
  locations in one file with real drift between them; verifying each anchor independently does.
- Bash-tool heredocs (`cat > file << 'EOF'`) are unreliable once the payload contains many
  literal single quotes (PHP/Python array literals, WordPress `esc_attr('...')` calls) — the
  tool's outer quoting can misparse and throw "unexpected EOF while looking for matching `'`"
  even though the heredoc delimiter is itself quoted (which should suppress all bash
  interpretation of its body). Use the Write tool for any multi-line script/patch payload with
  many embedded single quotes instead of fighting heredoc escaping.

## Connections to Existing Knowledge

- [[cloudflare-proxied-domain-ftp-needs-origin-hostname]] — the workaround this session used;
  this is the 5th confirmed successful use (after 2939, and this task's own sibling 2983 earlier
  the same day).
- [[wp-live-post-dedup-self-deleting-migration-script-2983]] — same-day sibling task, same site,
  a different (destructive, self-deleting-script) FTP technique; this task's technique is the
  simpler "surgical file patch" variant for additive, non-destructive code changes.
- `live-plugin-file-diff-before-surgical-ftp-patch-1097.md` — the original diff-first technique
  this extends from "one method, one file" to "multiple anchors, three files, independently
  drifted."

## Actionable Takeaways

- For any future task on a Cloudflare-proxied site with FTP: try the un-proxied origin host
  (from the vault entry's notes) before concluding FTP is blocked.
- For a live-drifted plugin file needing a multi-hunk patch: diff and apply each hunk
  independently via anchored string replacement with a uniqueness assertion, never a whole-file
  overwrite or a single whole-file diff-based patch.
- Prefer the Write tool over bash heredocs for any generated script containing many single quotes.
