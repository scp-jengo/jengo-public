# TaskManager 3784: "open attachments inline" is a server header problem, not only a frontend one

**Task:** JengoWork board 3, task 3784 (refined 2026-09-20). Ask: view images/PDFs/documents in an inline viewer instead of downloading.

## Finding
- `AttachmentsController.Download` returns `PhysicalFile(path, att.ContentType, att.FileName)`. Passing `fileDownloadName` makes ASP.NET Core emit `Content-Disposition: attachment`, so every click on an attachment link downloads, even with `target="_blank"`. A frontend-only viewer (iframe/img pointing at the same URL) would therefore still trigger downloads for PDFs.
- Inline `<img src="/api/attachments/{id}">` embeds (task 2972, Ctrl+V paste) already work, because `<img>` ignores the disposition. That is why images "worked" in descriptions but not from the attachment list. Do not read a working embed as proof the endpoint serves inline.
- The stored `ContentType` is client-supplied at upload. Serving inline by that value would allow stored XSS via an uploaded HTML/SVG on the app's own origin. Safe pattern: opt-in `?inline=1`, decide by file-extension allow-list (png/jpg/gif/webp/pdf/txt), `X-Content-Type-Options: nosniff`, everything else stays `attachment`. Never change the default download behaviour (API clients rely on it).
- No security headers (X-Frame-Options/CSP) are set app-wide today, so a same-origin PDF iframe works; a future frame-ancestors/XFO must allow same-origin.

## Process notes
- `skills/clickup-refinement.md` is ~700 KB: `Read` refuses it whole; use `Grep` for headings and `Read` with `offset`/`limit` <= ~80 lines per call for the mapping table (each row is huge).
- Base checkout `C:\projects\taskmanager` sits on stale `main`; read `origin/develop` via `git show`/`git grep` (see taskmanager-base-repo-checkout-on-main-gives-stale-file-reads-3655.md).
- PUT description+value+effort+intent_confidence together did NOT auto-advance backlog to refined (status still `backlog` in the PUT response); explicit status PUT was needed, matching jengowork-refined-auto-advance-blocked-by-extra-score-field-3054.md.

Related: taskmanager-tiptap-link-explicit-config-readonly-editable-1033.md (read-only render reuse).

## Update 2026-09-20 (round 2, human feedback after PR #141 merged)
- the owner's post-merge report "the log attached to this task is not viewable inline" had two causes, one real and one not code: (1) the allow-list (server `InlineContentTypes` + frontend `viewerKind`, kept in sync by hand) only had `.txt`, and the task's own attachment was a `.log` (stored as application/octet-stream) - PR #146 added .log/.md/.csv/.json, all served as text/plain + nosniff; (2) the LIVE site was still on the pre-#141 build.
- Cheapest way to tell deployed-vs-not for an inline feature: `curl -D - -o /dev/null -H "Authorization: <key>" "<internal-url><id>?inline=1"` on a known PNG - `Content-Disposition: attachment` means the feature is not live, whatever the merged PR says. (Same staleness family as [[taskmanager-post-merge-not-visible-comment-is-deploy-staleness-plus-real-ux-asks-3757]].)
- When a feature is allow-list based, check the task's OWN attachments/examples against the list before calling it done: the demo file the human will click is exactly the one the list forgot. List a task's attachments with `GET /api/items/{id}/attachments` (native route, works with the API key); upload with `POST` multipart `file`.
- Real-browser verification recipe worked unchanged: `ASPNETCORE_ENVIRONMENT=Development dotnet run --no-launch-profile --urls http://localhost:<port>` (scratch DB in gitignored App_Data), Playwright `channel='msedge'`, create board+item+attachments through `ctx.request`, kill only the recorded PID.

## Update 2026-09-20 (round 2 review, PR #146 merged as 8f71ba5)
- Bundled headless Chromium (`p.chromium.launch()`) has NO PDF plugin: a PDF inside the viewer iframe falls back to a download event, which looks like a real failure (it is not - the HTTP inline headers were correct). Verify the PDF frame with `p.chromium.launch(channel='msedge')` (Edge 153 renders the full PDF toolbar headless). Verify everything else in either browser; keep the header/HTTP asserts separate so the two failure causes stay distinguishable.
- Links in the attachment list read "📎 name" (icon + text), so Playwright `get_by_text(name, exact=True)` finds nothing; use `.attachment-list a` + `has_text`. Non-viewable types open a `target=_blank` popup that then downloads: listen for `download` on the context's new pages too, not just the main page.
- Merge-conflict trap: this repo's git uses diff3 conflict style, so AGENT_PROGRESS.md conflict blocks contain a third `||||||| <base>` section; deleting only the `<<<<<<<`/`=======`/`>>>>>>>` lines leaves a stray `|||||||` line. Simplest correct resolution for an append-only log: `git show origin/develop:AGENT_PROGRESS.md > AGENT_PROGRESS.md`, then append your own entry, then check `git diff origin/develop -- AGENT_PROGRESS.md` is pure addition.
- Comment gate applies to the reviewer's own testing move too: the first `PUT status=testing` returned 422 `{"gate":"comment","missing":["comment"]}` until the reviewer had posted its own comment; post the comment first, then PUT scores+status once.
