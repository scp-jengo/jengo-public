---
name: a client-platform-functions-php-preexisting-mojibake-baseline-3124
description: "a client-platform's wordpress/theme/functions.php already has 121+ pre-existing UTF-8-mojibake em-dashes on develop — grepping it for mojibake always returns nonzero baseline noise, and every new PR that writes a literal em-dash comment on this host adds a few more"
metadata:
  type: project
  originSessionId: task-3124-review
---

Reviewing PR #1385 (task 3124, focus-visible design system) surfaced that
`wordpress/theme/functions.php` in a client-platform already contains 121
pre-existing occurrences of the classic double-UTF-8-encoded em-dash
(`â€”` = U+2014's 3 UTF-8 bytes re-interpreted as CP1252/Latin-1 and
re-encoded), confirmed via `git show develop:wordpress/theme/functions.php`
— this is baked into `develop` itself, not something any one PR introduced.
PR #1385's own 4 new comments (each using a literal `—`) added 4 more,
bringing the count to 125, simply by being authored the same way every other
comment in this file already was.

**How this differs from [[review-pr-diff-introduces-real-utf8-mojibake-plus-bom-1581]]:**
that note's scenario is a PR's diff *corrupting* an existing, previously-clean
line during an unrelated edit (round-tripping the whole file through the wrong
codec) — a real, fixable regression, confirmed absent on the base branch.
Here the base branch is *already* saturated with this pattern; a new PR simply
continuing to author comments with literal `—` characters doesn't corrupt
anything that was clean, it just matches (and marginally grows) an existing,
uncorrected baseline. Applying that note's own detection check
(`grep -c "â€”\|â€™\|â€œ\|â€\|ï»¿"`) to this file will always return >0 —
before concluding a PR "introduced mojibake" in this file, diff the PR-head
count against `develop`'s own count (121, as of 2026-09-10) rather than
against zero.

**Why it doesn't matter functionally:** every instance found here sits inside
a PHP `/* ... */` comment — `php -l` stays clean, nothing executes or renders
to a visitor. This is a pure source-hygiene issue, not a live bug, and not
worth a CHANGES REQUESTED on its own.

**How to apply:** (1) when reviewing any PR touching this file, don't flag
mojibake as a regression unless the PR-head count exceeds develop's own
baseline by more than the number of genuinely new em-dash-containing lines
the diff adds; (2) when authoring new PHP/CSS comments in this repo on this
Windows dev server, prefer a plain ASCII `-`/`--` over a literal `—`/`–`
character — the same authoring path that corrupts ClickUp/JengoWork comment
fields (see the taskmanager-clickup-v2-comment-inline-curl-utf8-mangling
note) appears to also mis-encode literal em-dashes written into files via
this host's Edit/Write/heredoc tooling, and there is no lint/build/test gate
anywhere in this codebase that would ever catch it. A dedicated cleanup pass
on this one file (121+ instances, growing) could be its own small task if
source hygiene ever becomes a priority, but is out of scope for any
feature/fix PR that happens to touch it.
