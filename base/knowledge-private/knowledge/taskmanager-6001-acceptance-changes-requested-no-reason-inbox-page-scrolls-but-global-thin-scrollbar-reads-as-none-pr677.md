# TaskManager 6001: acceptance "changes requested" with no written reason; the Inbox scrolled but its scrollbar was the global 8px hairline (PR #677)

**Date:** 2026-10-21 | **Repo:** <github-org>/taskmanager | **Related:** [[taskmanager-6001-approval-screen-no-scrollbar-no-server-name-unidentified-triaged-v8-e3-u5-ic45-prioritize-input]], [[taskmanager-sidebar-resize-rail-is-cosmetic-plus-chromium-scrollbar-width-overrides-webkit-3783]], [[playwright-headless-hide-scrollbars-zeroes-gutter-and-taskmanager-sidebar-drag-resize-shipped-3783]]

## What happened
- PR #630 (another session, via the connector) merged `.inbox-scroll {flex:1; overflow-y:auto; min-height:0}`; my own draft PR #626 did the same thing and was a duplicate. The only test was a CSS-source assertion on `overflow-y:auto`.
- The human then set `human_acceptance = changes_requested` and the system moved the task back to `execute backlog`. **No comment says why.** The activity feed (`GET /api/items/{id}/activity`, newest first) only shows `Human acceptance: not_reviewed -> changes_requested`.
- A real-browser check showed the page DOES scroll on develop. What failed is the Done-when item "a visible scrollbar": `* { scrollbar-width: thin; scrollbar-color: var(--border) transparent }` gives the Inbox an 8px bar in the border colour, a hairline on the white page. The sidebar (task 3783) and the board (the owner 2026-10-07, "I want to be able to drag this bar") already had a 14px grabbable bar for exactly this reason. the owner has asked "where is the scroll bar" before (meeting 2026-09-14).

## How to handle this class of ticket
1. When acceptance is rejected without text, do not guess blindly: read the Done-when list, run the page in a real browser, and fix the item you can SHOW failing. Say plainly in the comment that the reason is inferred, and give implementation_confidence accordingly (55 here).
2. "Scrolls" and "has a visible scrollbar" are different checks. For a scroll container in TaskManager, copy the `.lanes`/`.board-canvas` block in App.css: reset `scrollbar-width`/`scrollbar-color` to `auto` (Chromium 121+ ignores `::-webkit-scrollbar` otherwise), 14px bar, `--text-muted` thumb with a 2px transparent border, plus the Firefox `@supports not selector(::-webkit-scrollbar)` fallback.
3. Playwright headless passes `--hide-scrollbars`; to see the bar launch with `ignore_default_args=["--hide-scrollbars"]`.
4. Search meeting transcripts for the user's earlier complaints (`search_transcript "scroll"`): they usually explain the real expectation.

## Throwaway verification harness (worked, ~5 min)
`node node_modules/vite/bin/vite.js --port 5299` started with `Start-Process -PassThru` (record the PID, kill only that PID), Playwright `page.route("**/api/**")` returning a mocked `/api/auth/me`, the page's own endpoint, and `[]` for everything else. Check `scrollHeight/clientHeight`, wheel-scroll, last row visible, light/dark, and a short-content case (scrollH == clientH).

## Host notes
- `vitest run` with the default forks pool timed out ("Timeout waiting for worker") on the busy host; `--pool=threads --no-file-parallelism` ran in 14s.
- `gh` had `GH_TOKEN` set to the <ambient-account> account; for <ci-account> repos take the token from `git credential fill` (see git-remotes-hold-no-tokens-5363).
- `npx tsc -b` on develop had one pre-existing error in `HumanAttentionView.test.tsx`; not caused by this task.

## Open
"Server name" is unchanged: the vault's `access-approvals` response (`AccessApprovalsController.Shape`) carries credential name, project, requester, reason only; a host line is a passwordmanager change and a separate task, and a team member has not answered which value he means.
