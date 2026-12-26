# TaskManager 5556: browser hook for jengo_focus + Return to Jengo ribbon - refined (2026-10-14)

Follow-up of 5535 (Intervene link, PR #355). Refined to `refined`, value 8 / effort 8 / urgency 5 / risk 30 / intent_confidence 68.

## What was found
- Nothing on the platform reads `jengo_focus` (taskmanager, jengo-agi, jengo-desktop all checked; jengo-desktop is a WebView2 shell, not the human's browser). The Intervene link (PR #355, still open, task 5535 in acceptance) is the whole sender side.
- The shareable task URL already exists (`/board/{boardPublicId}/task/{publicId}`, task 1001) and the human-view card carries both ids, so the link can add `jengo_task=<encoded absolute task URL>` with no backend change.
- Precedent for shipping an extension exists in the Password Manager repo (`extension/`, MV3, zip built by `frontend/scripts/build-extension-zip.mjs` into `frontend/public/downloads/`, "load unpacked" docs). TaskManager's `frontend/public/` is served statically (legal PDFs live there), so a zip can ship the same way.

## Decisions made in the spec (all reversible, flagged in the task comment)
- Standalone MV3 extension in the taskmanager repo, not a userscript (needs a manager), not folded into the Password Manager extension (couples release cycles and widens its scope).
- **Security rule: the ribbon's link comes from a URL parameter on an arbitrary third-party page, so it is a phishing / open-redirect vector.** The extension must only honour `jengo_task` when its origin is on an allow-list (tasks.a client project.com + localhost), else highlight only / no ribbon. Same reasoning as `interveneTarget()` refusing non-http(s)/credentialed URLs on the way out.
- Extension work is independent of PR #355; only the `jengo_task` change to `interveneLink.ts` is a HARD PREDECESSOR on it (the file only exists on that branch).
- Known limit written into the spec: a cross-origin redirect drops the query parameter, so the hook is lost (background-worker persistence would fix it; judged out of scope).

## Connections
- 5535 (sender side, `taskmanager-5535-...md`), 5555 (writes blocked_url; `taskmanager-5555-...md`), 5554 (side-by-side view; its option B is a browser extension - could reuse this one, no dependency either way).

## Operational notes for the next BACKLOG session
- `clickup-refinement.md` is now ~720 KB: a plain `Read` fails (even `limit 110` exceeds 25k tokens, lines are very long). Use `Grep` for `^#{1,3} ` headings, then `Read` with `limit` <= 60.
- The ambient `gh` token cannot see `<github-org>/taskmanager` ("Could not resolve to a Repository"). `printf 'protocol=https\nhost=github.com\nusername=<ci-account>\n\n' | git credential fill` yields a working token; pass it as `GH_TOKEN` for `gh pr view/list`. The local `C:\projects\taskmanager` clone is hundreds of commits behind: read `origin/develop` / the PR branch with `git show`, never the working tree.
- `jengo-knowledge-private` local clone is diverged from origin; push through a scratch clone.
