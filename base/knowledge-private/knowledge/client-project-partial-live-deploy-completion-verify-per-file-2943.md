---
title: A "Started" ClickUp comment claiming a live WP admin deploy can be true for only some of the changed files, not all
source: task 2943 (JengoWork board 1, a client project.com), 2026-09-06
type: discovery
tags: [wordpress, theme-editor, plugin-editor, a client project, deploy-drift, verification, concurrent-session]
relevance_to_jengo: extends the established WP admin Theme/Plugin Editor workaround for a client project.com — the live-shipping step is not atomic across files, so a resumed session must re-verify every changed file independently, not just the task as a whole
---

# A partial live deploy can look complete from the PR body / AGENT_PROGRESS text alone

## Core Claims
1. On task 2943, a prior session committed two commits across two repos
   (`a client project-wp-theme`: `front-page.php` + `page-services.php` +
   `assets/css/global.css`; `a client project-wordpress`:
   `class-b2bk-organization-schema.php`), opened both PRs, and left
   AGENT_PROGRESS.md entries saying "Left: still need to ship live via WP
   admin Theme/Plugin Editor" — an honest, accurate snapshot at commit time.
2. Independently, the PR *bodies themselves* already used past-tense
   "shipped live directly via the WP admin Theme File Editor" language
   (template text copied from the established convention for this project,
   written before the deploy actually happened) — this is aspirational/
   template phrasing, not evidence, and must not be trusted over an actual
   live check.
3. When resumed ~7 hours later, live verification showed the deploy had
   partially happened: the Organization schema (plugin) and the homepage
   CTA content (`front-page.php`) were ALREADY live, matching git exactly —
   but `page-services.php`'s new section and `global.css`'s new CTA styling
   were NOT live at all. Someone (or some earlier automated step) had
   clearly gone through the Theme Editor for `front-page.php` but the
   session ended (crash/timeout) before reaching the other two files.
4. This means "the deploy step" for a multi-file task on this project is
   NOT atomic — each file is its own separate Theme/Plugin Editor save
   action. A resumed session MUST live-verify every changed file
   independently (grep the live HTML/CSS for a distinctive string unique
   to the change), never assume "PR says shipped" or "one file confirmed
   live" implies the rest are too.
5. `assets/css/global.css` on this project has drifted far enough from git
   (551 fewer lines, ratio 0.55 vs the pre-task git version) that the
   original diff's insertion anchor (a section named
   "WPForms Newsletter Form Styling") doesn't exist in the live file at
   all. The safe move for a brand-new, uniquely-named CSS class block with
   no live analog to patch is to append it to the end of the live file
   rather than trying to find/recreate a stale anchor point — CSS is
   order-independent for a genuinely new, non-conflicting class selector.
6. `page-services.php` was much closer to git (ratio 0.997) but still had
   one extra live paragraph (a blockchain-registry comparison) not present
   in the git worktree — confirming the general project rule that even a
   "nearly clean" diff needs the live content fetched and patched directly
   (per [[wp-theme-editor-self-test-blocks-drifted-file-overwrite-1091]]),
   not assumed identical just because the earlier files (front-page.php)
   turned out to match.

## Architecture / Mechanism
The WP admin Theme/Plugin Editor deploy technique (see
[[wp-admin-theme-editor-live-content-fix-bypasses-archived-repo-789]]) is
performed file-by-file via separate navigations + AJAX saves. There is no
"deploy this PR" all-or-nothing action — a session interrupted mid-sequence
leaves a genuinely inconsistent live state where some files reflect the new
commit and others don't, with no marker anywhere (git, ClickUp, or the PR)
recording which files actually got the treatment.

## Implications for Jengo
- When resuming an a client project.com task where a PR/AGENT_PROGRESS entry
  already exists (Scenario B / "IF AN OPEN PR EXISTS"), do not treat "the
  PR was opened" or "one file is confirmed live" as proof the whole change
  set shipped. Enumerate every file in the commit's diffstat and
  cache-busted-fetch/grep each one's own distinctive change independently.
- When a live CSS/PHP file has drifted enough that the git diff's insertion
  anchor doesn't exist, don't force-fit the original diff — check whether
  the new block is order-independent (new unique class names) and append
  to end-of-file instead of hunting for a stale anchor.
- The existing `wp_deploy` recipe (CodeMirror `setValue()`/`.save()` +
  AJAX response check) is unchanged; what's new here is the surrounding
  discipline of per-file live verification before trusting any
  "started"/"shipped" claim from a resumed or handed-off task.

## Connections to Existing Knowledge
- [[art-revisionist-repos-archived-no-reason]] — standing archived-repo
  context, the reason this project uses live WP-admin edits instead of
  git-deploy at all.
- [[wp-admin-theme-editor-live-content-fix-bypasses-archived-repo-789]] —
  the base CodeMirror recipe this confirms again, unchanged.
- [[wp-theme-editor-self-test-blocks-drifted-file-overwrite-1091]] — the
  prior finding that live content must be fetched and patched directly,
  never overwritten with a git-sourced file; this task's `page-services.php`
  (small drift) and `global.css` (large drift) are two more data points for
  "always fetch live first," at two very different drift magnitudes.

## Actionable Takeaways
- On any future a client project.com TODO dispatch that finds an existing
  worktree/PR: diff the commit's file list, then independently
  cache-busted-verify EACH file's own distinctive change live before
  concluding the task's deploy step is complete or incomplete.
- Prefer appending genuinely new, uniquely-named CSS blocks to end-of-file
  over patching a git-diff anchor that may not exist live.
