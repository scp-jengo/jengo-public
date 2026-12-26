# Jengo Listings 5922 - the live 9-session course exists only on the test server; a deploy from develop would revert it (2026-10-19)

Backlog refinement of "Course sessions 5-9 need substantially more content" (board 89). Ended `refined`, ic 76, V34/E21/U8/R30.
The ticket reads like "edit five sessions of a course in this repo". It is not. Where the content really lives is the whole finding.

## Where the course actually lives
| Layer | Live (test.a client project.com) | In git (owner/jengo-listings develop) |
|---|---|---|
| Course data | `C:\deployed\jengo-listings\scraper\data\courses.json`, 32 KB, record `ai-software-lifecycle-v1`: `content_html` 27.7 KB = 9 pages joined by `<hr />`, plus `page_titles` | 15 KB, `content_html` built from `ai-software-lifecycle.md` = the OLD 10-step guide, no `page_titles` |
| Learn template | `plugin/templates/listing-course-learn.php` 24.5 KB: splits `content_html` on `<hr>`, `/learn/N/` pages, tool selector (Claude/Codex/OpenCode/Cursor/Windsurf) + OS selector, TOC "All sessions", prev/next | 14.4 KB single-page template, no `/learn/N/` rewrite rule |
| CoachOS tenant `a client project` | holds only HTML, CSS, JavaScript, Python courses (checked via `/api/cursussen`, read-only) | the 5818 adapter `coachos_courses.py` is deployed on the server too and is not in any pushed branch |

So: not CoachOS, not git. The static pilot was edited on the server (files dated 2026-10-15 08:55).

## The trap
`deploy_courses.py` uploads `scraper/data/` and the whole WP plugin from the local checkout, and `scripts/build_course_content.py` rebuilds every
record's `content_html` from `scraper/data/<slug>.md`. Either one run from develop silently turns the live 9-session course back into the old
single-page 10-step guide (and the plugin deploy also loses `/learn/N/` routing). No error, no warning. The refinement therefore makes "commit the
live data + template to git first" the FIRST Done-when item, before any new content is written.

## Smaller findings
- "Session 5 is missing author + difficulty metadata": not reproducible. The hero badges (Intermediate, duration, the owner) come from the course
  record and show on all 9 pages. Read as course-level; no scope added.
- Session 4 teaches ClickUp and Jira (not JengoWork), so the phone session must build on those.
- Claude mobile reaches MCP through connectors set up in claude.ai settings (OAuth), not the `headers: Authorization` JSON of session 4; the spec tells
  the implementer to verify against current Anthropic docs before writing it.
- The deployed plugin is a MIX, not just "ahead": learn template richer than git, `class-listings-seo.php` smaller than git (3.3 KB vs 19 KB). Compare
  per file before any plugin deploy. Related: [[jengo-listings-5369-wp-localize-script-stringifies-geo-false-test-site-plugin-and-service-lag-develop]].

## Tooling notes
- Read-only server probes: paramiko with vault (credential needs BOTH ids: `vault-api.py credential <project> <id>`), PowerShell via `-EncodedCommand`; a `.ps1`
  file passed as `@path` avoids quoting hell. Mask `env.cmd` values before printing.
- CoachOS login for reading: vault, `POST /api/auth/login` with `gebruikersnaam`/`wachtwoord`/`tenant`.
- Live learn pages answer `curl -A "Mozilla/5.0"`; split on `id="learnBody"` and `<nav class="page-nav"` to get one session body.
- Description cap 2485 ASCII: build script asserts length + ASCII before the PUT; first draft was 2541.

Related: [[jengo-listings-5724-a client project-source-site-vs-live-collections-gap-map-quotes-tools-courses-members]].
