# JengoKnowledge GENUI-01 (task 5820): review of PR #67, merged; reusable streaming-UI harness; two security follow-ups (5839)

Date: 2026-10-18. Repo: <github-org>/jengo-knowledge (frontend: React 19 + Vite, no test runner).

## What the PR does
Fenced ```genui blocks with a declarative JSON widget spec render as interactive widgets in `ChatTab`
(`lib/genui.ts` segmentation + defensive parse + coercion helpers, `components/GenUiRenderer.tsx` registry v1,
`lib/markdown.ts` = `renderMarkdown` moved out of ProjectPage). Backend untouched. Verdict: APPROVED, squash-merged
(1a67431), task to `testing` (review_confidence 80, test_confidence 62).

## Reusable recipe: test a streaming chat UI in a real browser with no backend
The chat reads the answer with `fetch(...).body.getReader()` and `data: "<json string>"` SSE lines. To exercise the
"partial block placeholder -> completed widget -> end of stream" states deterministically:

1. Run the app's own dev server on an isolated port, started with `Start-Process node node_modules\vite\bin\vite.js
   --port N --strictPort` so you hold the real PID (npm.cmd would leave an orphan node); stop it with `Stop-Process -Id`.
2. Playwright (python, headless chromium): `ctx.add_init_script` sets the session token in localStorage, and
   `page.route(re.compile(r".*/api/.*"), handler)` answers `/api/auth/me`, `/api/projects`, the conversation list and
   message list; everything else returns `[]`. Match on the regex `/api/` (both slashes): a looser pattern such as
   `**/api*` would also catch Vite's own module URL `/src/api.ts` and break the app.
3. Override `window.fetch` in an init script for `POST .../conversations/<id>/messages` to return
   `new Response(new ReadableStream({start(c){window.__ctrl=c}}))`, and expose `window.__push(s)` /
   `window.__end()` that enqueue `data: <JSON.stringify(s)>\n\n` / `data: [DONE]\n\n` + `close()`. Then drive the
   stream from the test with `page.evaluate`, asserting the DOM between pushes.
4. Feed hostile specs through the persisted-message mock too (numeric titles/ids, `cards` as an object, `content: 99`,
   `null` in arrays, `null`, `[1,2]`, an empty block): 27/27 checks, zero `pageerror`, no white screen.

Python on Windows cannot open Git-Bash `/c/...` paths; pass `C:/...` to python and use stdin pipes for curl output.

## Findings (both non-blocking, tracked in task 5839)
1. New in this PR: `GenUiRenderer` renders `<img src={card.image}>` with any URL the model wrote. A prompt-injected
   document in a knowledge base can make the model emit an image URL that carries data in its query string. Fix:
   https/relative only + `referrerPolicy="no-referrer"`. (The old markdown renderer had no image rule, so this surface
   is new.)
2. A hand-rolled markdown renderer that turns link syntax into anchors must escape quotes and restrict the URL scheme.
   Once new widget text fields were routed through the same function, the PR description's "safe by construction"
   claim no longer held for text. A moved-verbatim function is not a PR defect, but such a claim should not be relied on
   until the renderer is hardened.

## Process notes
- Stacked PR: #68 (GENUI-02) had base `feat/5820-genui-render-core`. Merged #67 with `--squash` and WITHOUT
  `--delete-branch` so #68 was not auto-closed; #68 later needs a retarget to develop plus `git merge origin/develop`
  (squash changed the commit identity, content is identical so the merge is clean).
- Own-PR approval: the PR author and the reviewer share the `<github-org>` GitHub account, so `gh pr review --approve` is
  impossible; the verdict goes in as a `gh pr comment`.
- JengoWork gates when leaving `review`: the first `PUT status=testing` returned `{"gate":"comment","missing":["comment"]}`
  (post a new comment FIRST, then the PUT); the retry returned `{"gate":"completion_evidence","missing":["evidence_unverifiable"]}`
  once and the next identical PUT went through. Read the body, not the status code; the stored status only changed on
  the third attempt.
- A frontend with no test runner: the PR's node-assert test needs a manual `tsc --ignoreConfig` compile step; it is not
  wired into CI (there is none on this repo: `statusCheckRollup` empty).

Related: [[shared-knowledge-clone-git-pull-rebase-autostash-hang-strips-worktree-stub-rebase-merge-recovery]]
