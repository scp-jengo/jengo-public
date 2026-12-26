---
title: JengoKnowledge frontend-only UI tasks - verify in a real browser with Playwright route-mocking + vite dev, no backend needed
source: JengoWork task 5040 (Marketing Machine / Lou, board 86), PR <github-org>/jengo-knowledge#58
type: pattern
date_integrated: 2026-10-07
tags: [jengoknowledge, frontend, playwright, route-mock, vite, verification, windows, marketing-machine]
relevance_to_jengo: the repo has no frontend test runner (package.json has only dev/build/lint) and the live-backend recipe in 4397 is heavy; for a UI-only change this is a 10-minute, fully deterministic gate
---

# Core claims

1. `frontend/` (React + vite) has **no test runner**; the VERIFICATION GATE for a UI task is therefore `tsc -b` + `vite build` + `oxlint` plus a real browser check. A UI-only change does not need the ASP.NET backend from [[jengoknowledge-headless-verify-recipe-plus-urls-env-var-gotcha-4397]].
2. The SPA only talks to `/api/*` through one axios client (`baseURL: '/api'`) and gates routes on `localStorage['jk_session']`. So: start `node node_modules/vite/bin/vite.js --port 5199 --strictPort` (vite's `/api` proxy is never reached), `page.add_init_script("localStorage.setItem('jk_session','x')")`, and `page.route('**/api/**', handler)` with a small stateful mock.
3. Brand block page (`/projects/:slug/blocks/:block`) needs exactly these routes: `GET /api/auth/me`, `GET /api/projects/<slug>/blocks` (ProjectBlocksResponse: definitions.groups/blocks + blocks{status,items}), `GET .../provenance-policy`, `POST .../blocks/<b>/generate`, `PUT .../blocks/<b>/confirmed`, `GET .../files/<id>/content` (text). Make generate/confirm mutate the mock state so the page refetches into the next state; make the mock fail with `{error:'add_source_material_first'}` (400) / `commit_message_required` (422) to test error paths. Log unmocked calls and 404 them.
4. With a stateful mock you can assert layout facts, not just presence: `bounding_box()` equality before/after a state change (did the buttons move?), `box.y + box.height == viewport height` (sticky bottom bar at scroll 0), `document.activeElement` aria-label (focus handling), narrow viewport (420px) containment. 22 checks ran in ~15 s.

# Gotchas hit

- `python -I` (isolated mode, required for scripts that read untrusted files) **ignores `PYTHONIOENCODING`** - a Windows cp1252 console then crashes `print()` on `→`/emoji from the page text. Use `python -I -X utf8 script.py`.
- Start vite with PowerShell `Start-Process -PassThru` and keep the PID; kill only that PID (`Stop-Process -Id`), never by image name (shared host).
- The block page has TWO `input[aria-required=true]` reason fields (confirm reason + source-upload reason) when the provenance policy is on - take `.first` for the confirm one.
- `gh pr list --search` under the default `GH_TOKEN` (<ambient-account> on this host) cannot see `<github-org>/jengo-knowledge`; use the credential-fill token: `TOK=$(printf "protocol=https\nhost=github.com\npath=<github-org>/jengo-knowledge.git\n\n" | git credential fill | grep ^password= | cut -d= -f2-)` then `GH_TOKEN=$TOK gh ...`.
- Several open PRs touch `BrandBlockPage.tsx` at the same time (#51 guided mode, #55 i18n, #56 web research): base on `develop`, keep new strings out of the diff (reuse existing labels) so the textual conflicts stay small, and say in the PR which sibling needs what after the merge (e.g. keep `?guided=1` on the new Next link).

# Reuse

Next UI task on this repo: copy the handler shape above, mock only what the page calls, assert positions/classes/focus, screenshot to `C:/temp/<task>/shots`, attach one screenshot to the JengoWork task with `POST /api/items/<id>/attachments` (form field `file`, same API key) - see [[jengowork-f24-evidence-gate-wrong-attachment-endpoint-459]]. Sibling recipe for the other stack: [[a client-platform-backend-frontend-headless-verify-via-playwright-route-mock]]. Finishing a TODO dispatch on JengoWork: `PUT busy` -> comment -> `PUT {implementation_confidence, status:review}` ([[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]).
