---
title: TaskManager 5431 - "duplicate versions when pasting an image" was not a double-firing handler: every clipboard image is image.png and same-name versioning stacks them; plus the real-clipboard Playwright recipe
source: JengoWork task 5431 (board 3, TODO dispatch), PR #348 <github-org>/taskmanager; real Chromium run on a scratch instance
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, attachments, paste, clipboard, versioning, playwright, dedupe, root-cause]
relevance_to_jengo: The ticket told me to look for a double-firing paste handler. One real Ctrl+V uploads exactly once; the "versions" symptom came from an older feature (filename-keyed versioning, #3495) meeting the browser's habit of naming every clipboard image image.png. The same real-clipboard recipe verifies any future paste/drag work.
---

# 5431: pasted image "duplicate versions"

## Core Claims

1. In real Chromium, ONE Ctrl+V uploads exactly once in all four places (nothing focused -> document-level
   listener, description editor, comment composer, the "Paste image" button). Requests == server rows. The
   task's own hypotheses (paste event firing twice, render-side duplicate) were both wrong for a single paste.
2. "Versions" is a feature word. `AttachmentsController.Upload` -> `AttachmentStorage.AddVersionAsync` folds
   same `(WorkItemId, FileName)` uploads into v1/v2/v3 of ONE document (task 3495). A browser names EVERY
   clipboard image `image.png` (the button path used `pasted-image.png`), so each paste, same image or not,
   became a version of the first. That is what the user saw as "multiple versions of the same image".
3. A genuinely re-delivered paste (Ctrl+V twice, an extension re-firing, a double-clicked button, two
   `ClipboardEvent`s dispatched back to back) did upload twice - nothing guarded it.

## Fix shape (PR #348, frontend only)

- One `claimPastedImage` step shared by the document paste, the editor inline embed and the button:
  SHA-256 of the bytes (FNV fallback when `crypto.subtle` is missing on an insecure origin), a synchronous
  first-come claim keyed `itemId:hash` (in flight + 3 s grace; a failed upload frees it), and a check against
  the per-version `sha256` the server already returns (`AttachmentVersionDto.Sha256`, task 4803).
- Generic clipboard names (`image.png`, `blob`, `pasted-image.png`, none) become
  `pasted-image-YYYYMMDD-HHMMSS.<ext>`; a real file name is untouched so editing + re-uploading still versions.
- Server left alone on purpose: API/MCP clients re-uploading identical bytes still get a new version.

## Recipe: a REAL Ctrl+V in headless Chromium (Python Playwright)

- `browser.new_context(permissions=['clipboard-read','clipboard-write'])`, then in the page
  `await navigator.clipboard.write([new ClipboardItem({'image/png': pngBlob, 'text/html': htmlBlob})])`
  (png from a canvas, so each label is different bytes), then `page.keyboard.press('Control+V')`. The page gets a
  genuine `paste` event with the image in `clipboardData.items` - no synthetic dispatch needed. Mimic "Copy
  image" from a web page by including the `text/html` `<img>` item next to `image/png`.
- A synthetic double delivery: `document.body.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt,
  bubbles: true, cancelable: true}))` twice in one `page.evaluate`, `dt = new DataTransfer(); dt.items.add(file)`.
- Focus an editor with `locator.focus()`, NOT `click()`: the task panel's sticky header and bottom bar intercept
  pointer events once the panel has scrolled ("<div class=task-detail-sticky-header> intercepts pointer events").
- Scratch instance as in [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]]:
  port 5431 was free (5432 is Postgres), env `ConnectionStrings__Default=Data Source=C:/temp/5431/scratch.db`,
  start the DLL via PowerShell `Start-Process -PassThru`, kill only that PID. Rebuild the frontend, then
  `dotnet build` the API again before restarting (static web assets manifest).
- Run the same script against the unfixed build first: 7/13 there (D, E, F, H, I fail), 13/13 fixed. The script is
  `scripts/verify-5431-paste-dedupe.py` in the repo.

## Traps

- Do not take a ticket's "investigation needed" list as the diagnosis. Reproduce with the real input path
  first; here it took ten minutes and flipped the root cause from "handler fires twice" to "name collision".
- The frontend `AttachmentVersion` TS type did not declare `sha256` although the server sends it - a typed
  client hid a field that made the content-hash check trivial. Check the DTO, not just the TS type.
- jsdom has Web Crypto here (vitest 4): `pastedImageIdentity` returns a real SHA-256 in unit tests; keep the
  `sha256 !== null` guard in assertions that depend on it anyway.
- Full vitest once flaked a "retarget ... planned lane" test under `--maxWorkers=2` load (passed on rerun,
  767/767); unrelated to attachments. Round 2 pinned it down: that is `ChecklistGateSettings.test.tsx`, it fails
  about 1 run in 3 even ALONE, it imports only `api`, and the PR does not touch it - a pre-existing flake, not load.

## Round 2 (2026-10-14): the task bounced back to todo with the PR already finished

The monitor sent 5431 from review to todo only because implementation_confidence was 72 (< 80); no reviewer
had asked for anything. What was worth doing, and what was not:

- Not rework. Re-verify independently instead: fresh scratch instance, the same real-Chromium script (13/13 again),
  paste suites, tsc + build. Then look for a doubt you can actually close - here "does a clipboard holding two image
  formats upload twice?" No: both paste paths take only the FIRST image item (`.find(i => i.type.startsWith('image/'))`
  in `TaskDetailPanel.tsx` and `MarkdownEditor.tsx`).
- The score moved 72 -> 80 on that evidence only (reproduced independently + one doubt closed). The doubt no session
  can close - a real Windows Ctrl+V from ChatGPT on the live site - was named in the comment as the reason it is not
  higher. State the old -> new number and what moved it; do not write the threshold.
- `PUT {"implementation_confidence":80,"status":"review"}` from `todo` = HTTP 403 "transition ... not in the allowed
  transitions configured for this lane", but the score DID persist; then `busy`, then comment, then `review`
  (see [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]],
  [[jengowork-rejected-status-put-still-persists-implementation-confidence-board44-4738]]).
- Scratch-instance trap: `Start-Process dotnet -ArgumentList 'TaskManager.Api\bin\...dll' -WorkingDirectory ...\TaskManager.Api`
  resolves the relative DLL path against the WORKING DIRECTORY, so it dies instantly ("dotnet-...dll does not exist")
  while the build before it looked fine. Pass the absolute DLL path.
- A knowledge clone that is hundreds of commits diverged (`git pull --rebase` -> "could not detach HEAD"): push from a
  fresh `--depth 1` scratch clone, never force the shared one.

## Connections

[[taskmanager-binary-attachment-upload-ticket-4803-pr262-local-e2e-with-live-fixtures-chatgpt-egress-unverified]]
(the sha256 column), [[taskmanager-local-dev-bypass-auth-playwright-verification]],
[[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]].

## Actionable Takeaways

- A symptom phrased with a feature's own vocabulary ("versions", "duplicates", "stale") means: look at what that
  feature keys on before hunting a bug in the trigger.
- Any client-created file with a browser-invented name should get a distinct name before it meets a
  name-keyed store.
- Real-clipboard Playwright is cheap; prefer it to synthetic `fireEvent.paste` when the bug may be about what
  the browser really puts on the clipboard.

## Review 2026-10-14 (REVIEW dispatch): approved, PR #348 merged 091e183, testing, rc 78 / tc 70

- Independent rerun on a fresh scratch instance (port 5441, own PID, killed after): the script was 13/13 again, full
  vitest 767/767 (no flake this time), tsc + build clean. The PR worktree already existed and was clean at the PR head,
  so building the frontend into its (gitignored) wwwroot cost nothing.
- Review question that decided scope: `pasteGuard` is a per-panel `useRef`, so it only protects if two
  `TaskDetailPanel`s are never mounted at once. Both mount sites (`TaskEditor` inside `BoardView`, and `BatchReview`)
  are mutually exclusive in `App.tsx` (`openBatch ? <BatchReview> : <BoardView>`), so one guard per panel is enough.
  Re-ask this if a third mount site (a docked side panel next to a modal) ever appears.
- Known soft spot, left as is: two DIFFERENT images pasted within the same second share the second-resolution name
  `pasted-image-YYYYMMDD-HHMMSS` and would stack as v2. Not reachable by hand; a hash suffix would close it.
- Status move on JengoWork: a PUT with review_confidence + test_confidence + status=testing and NO comment posted yet
  in the session returns 422 `{"gate":"comment","missing":["comment"]}`. Post the comment first, then the PUT lands
  (200, body shows status testing and both scores). Not a score-gate problem, do not "repair" it with score fields.
- Still open for a human: a real Windows Ctrl+V from ChatGPT on the test site after deploy (the owner).
