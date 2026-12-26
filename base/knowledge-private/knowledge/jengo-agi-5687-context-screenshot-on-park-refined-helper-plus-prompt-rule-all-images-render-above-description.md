# jengo-agi 5687: context screenshot when parking a task - refined (2026-10-17)

Task 5687 (agent half of TaskManager 5424). Refined to `refined`, value 13 / effort 8 / urgency 5 / risk 35 / intent_confidence 72.

## Facts found while refining (verified against origin/develop, not the ticket text)

- **Display half renders EVERY image attachment** of a task in a human-input lane above the description (TaskManager PR 462, `TaskDetailPanel.tsx`, `data-testid="context-screenshots"`). It keys on the lane at read time, so upload order vs the lane move does not matter. Consequence: a screenshot from an earlier park stays on top after a later, different park and misleads. The spec therefore adds "re-park replaces older `context-*` files, never touches other attachments" (attachments with the same filename become versions of one document, task 3495; different slugs would pile up).
- **Uploading an attachment writes an activity row, not a comment** (`AttachmentStorage.AddVersionAsync` -> `ActivityLogger.Log`). The task 5426 `input_summary` gate looks at the newest comment, so uploading before the status PUT cannot break it.
- **jengo-agi has no code-level browser step.** Sessions are Claude CLI runs that PUT the status themselves; the pause path is the shared `ClickUpHumanStyle` constant in `Services/AgentCoordinator.cs` (used by Todo, Review, Testing, Watchdog and Backlog prompts; its comment template already carries an `[optional screenshot attachment]` slot). `TaskScoreGate` parks are C# but have no page, so they stay text-only. Same finding as sibling task 5555 (blocked_url fields), which edits the same block: not a predecessor, expect a textual merge.
- **The deployed folder `C:\deployed\jengo-agi` has no `scripts/` directory.** Only `provider-broker/**` is copied (`JengoAGI.csproj` Content/None Update). A helper under `scripts/` that a prompt tells agents to run must be shipped the same way (or live in jengo-system-private/tools next to vault-api.py), otherwise the prompt points at a path that does not exist on the host that runs the sessions.
- Python Playwright imports on this host and Chromium lives in `C:\ms-playwright` (`PLAYWRIGHT_BROWSERS_PATH`), so a headless capture helper is realistic. A fresh headless browser has no logins: `--url` shows a public page or a login wall, a logged-in view has to come from the agent's own screenshot (`--file`).

## Process lessons

- The Definition-of-Ready template with 5 Done-when items and a real machine-check list does not fit the 600-1500 char target; the 2485 hard cap took six trim passes. Draft with a builder script that asserts `len(DESC) <= 2485` and ASCII-only from the first draft (Write-tool file under `C:/tmp/<task>/`, `BODY=$(python build.py)`, live-status re-check, then pipe to curl).
- First JengoWork GET of the session returned HTTP 429 with an empty body; `python json.load` on it fails with a confusing "Expecting value". Check status with `curl -i` first, wait ~20 s, retry.
- `jengo-knowledge-private` local clone was diverged (ahead 610 / behind 1214) and dirty: pushed from a fresh scratch clone instead.

Related: [[taskmanager-5555-blocked-url-pause-flow]] (sibling spec), TaskManager PR 462 (display), 5425 (upload mechanism), 5426 (one-line ask gate).
