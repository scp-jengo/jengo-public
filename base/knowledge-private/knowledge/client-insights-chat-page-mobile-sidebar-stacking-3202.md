---
name: a client-insights-chat-page-mobile-sidebar-stacking-3202
description: a client Insights /chat page DOM order + CSS grid collapse explains "intro block before chat" and nested-scrollbar reports
---

# a client Insights /chat page: mobile stacking puts the history sidebar above the chat

Task 3202 (JengoWork board 2, 2026-09-10) reported three symptoms on `/chat/`: an
"Explore the complete register" intro block appears before the actual chat, the page
doesn't open with chat history visible, and there's a nested scrollbar inside the chat
panel. All three trace to concrete, verifiable causes in the same two files (kept in
sync per the repo's two-render-path convention):

- `wordpress/react-frontend/src/pages/ChatPage.tsx` and its PHP mirror
  `wordpress/theme/page-chat.php` render `<aside class="bi-chat-sidebar">` (mounts
  `ChatHistorySidebar.tsx`) BEFORE `<div class="bi-chat-main">` (breadcrumb, hero
  "Ask the / Register.", then `#bi-chat-root` for `ChatWindow.tsx`).
- `main.css`'s `.bi-chat-shell` is `display:grid; grid-template-columns: 300px
  minmax(0,1fr)` on desktop (sidebar and chat side-by-side, no ordering bug visible),
  but at `<=900px` it collapses to `grid-template-columns: 1fr` and the sidebar becomes
  `position:static` — at that point the DOM order takes over and the sidebar (and
  everything in it) renders ABOVE the hero+chat, not beside it.
- `ChatHistorySidebar.tsx` always renders a `.bi-chat-sidebar__cta` block at the
  bottom of its own content ("Explore the&lt;br/&gt;complete register", linking to
  `/search-register/`) — unconditionally, regardless of whether the user has any
  saved sessions. On mobile this CTA is the last thing before the hero, i.e. exactly
  the "intro block before the actual chat" a reviewer would scroll past.
- The nested scrollbar is `.bi-chat__messages:has(.bi-chat__msg)` in `main.css`
  (~line 2764) — a deliberate `max-height: calc(100vh - 430px); overflow-y: auto`
  rule that only activates once a real message exists (the empty
  welcome/suggested-topics state is intentionally unconstrained, per the CSS's own
  comment). This is a designed "cap and scroll internally" behavior, not a bug — but
  it's exactly what a "single page scroll" Done-when criterion asks to remove.
- `ChatWindow.tsx` already restores an active session's messages on mount (from
  `localStorage` — there is no history REST endpoint, everything is client-side:
  `bi_chat_sessions`/`bi_chat_active_session` keys), so the "doesn't open with history
  visible" symptom is most likely the same mobile-stacking issue, not a separate
  restore-on-mount bug.

**Reusable takeaway:** on this repo's `/chat` page, a UI ordering bug report should
always be checked against the `<=900px` breakpoint first — the desktop grid layout
and the mobile stacked layout can behave completely differently even though DOM order
never changes, because `position:static` only "activates" DOM order on mobile.

Related: task 3091 (chat's login-redirect gate to wp-login.php) touches the same
`page-chat.php` file but a different code path (the guest/restricted branches at the
top of the file) — don't conflate the two when reviewing a fix for either.
