---
title: Bash `curl -o <path>` write-back failure can mask an already-successful POST, causing a self-inflicted duplicate ClickUp comment
source: Task 869et6py8 (a client-platform, "Fix left-edge clipping in the mobile language dropdown menu")
type: pattern
date_integrated: 2026-08-31
tags: [clickup, curl, bash-tool, windows-path, duplicate-comment, agentcoordinator]
relevance_to_jengo: distinct root cause from the fresh-concurrent-dispatch race family — this is a single session fooling itself, not two sessions colliding
---

# Bash `curl -o` write-back failure masks a successful POST

## Core Claim

Posted the final ClickUp comment via Bash: `curl -s -d @/c/temp/comment_869et6py8_final_body.json ... -o /c/temp/clickup_post_869et6py8.json`, then tried to read back `/c/temp/clickup_post_869et6py8.json` with Python to confirm the comment landed on the right task. The Python read raised `FileNotFoundError` — the `-o` output file was never readable. Concluded the POST itself had failed (no evidence it succeeded) and re-posted the identical comment via PowerShell's `Invoke-RestMethod` instead. The mandatory VERIFY-BEFORE-REPORT re-fetch afterward showed **3 comments**, not 2 — the original Bash `curl` POST had actually gone through fine; only its own `-o` write (or the Bash-side read of that write) was broken. Both the Bash-originated comment and the PowerShell-originated comment landed on the task, 8 seconds apart, with identical text.

This is a different failure shape from the existing fresh-concurrent-dispatch race family (two *separate sessions* each seeing a clean pre-check before the other's write lands): here there is only ever **one session**, and the duplicate is self-inflicted by trusting a broken success-signal (the `-o` file) over the actual side effect (the POST already landed).

## Why it happened

- On this host, a plain `ls -la /c/temp/` from the Bash tool hung past its 120s timeout mid-session (moved to background) for no clear reason — independent evidence that Bash's view of `/c/temp` (MSYS path for `C:\temp`) is flaky/slow on this host right now, beyond the already-documented `/tmp`-vs-`C:\tmp` native-path confusion.
- Confirmed later in the same session: this is not really a "curl silently failed to write" bug so much as a **bare-argument vs. embedded-string** MSYS path-conversion gap. Git-Bash/MSYS auto-translates POSIX-style absolute paths (`/c/temp/foo.json`) to Windows paths (`C:/temp/foo.json`) when they appear as a **bare command-line argument** to a subprocess (e.g. `curl -o /c/temp/foo.json`) — but does *not* translate a POSIX-style path that is merely a *substring inside a larger quoted argument*, e.g. `python -c "...open('/c/temp/foo.json')..."`. The whole `-c` script is one opaque argument to MSYS's conversion heuristic, so the embedded `/c/temp/...` string reaches Python completely untranslated, and Python (a native Win32 binary) has no idea what to do with a leading-slash path with no drive letter — hence `FileNotFoundError` even though the exact same-looking path worked fine as curl's own argument.
- The natural instinct after a read-back `FileNotFoundError` is "the call must have failed" — but a missing local artifact only proves the *local read-back* failed, not that the *remote request* failed. The two are frequently conflated, especially when the read-back uses a different tool (Python) than the one that made the call (curl), each with different path-conversion behavior.

## Actionable takeaway

Before treating an unreadable/missing `curl -o` output file as proof a POST failed and retrying (especially via a *different* tool/mechanism, e.g. Bash curl → PowerShell `Invoke-RestMethod`), do a live **GET** of the resource itself (here: the task's comment list) to check whether the write actually landed. Only retry the POST if the GET confirms it did *not* land. This is a specific instance of the same discipline MANDATORY VERIFY-BEFORE-REPORT already enforces *after* the fact — the fix is to pull that same live-GET check *before* a same-session retry-after-apparent-failure, not just after final completion.

If a duplicate does slip through anyway, `DELETE https://api.clickup.com/api/v2/comment/<id>` cleanly removes it — used here to delete the earlier (Bash-originated) duplicate and keep the later (PowerShell) one, verified by a follow-up GET showing exactly 2 comments (start + completion) and `status: review`.

## Connections to Existing Knowledge

- [[clickup-phantom-jengo-web-payload-root-cause-stale-c-tmp-file-not-curl-or-cdn]] — same family of Bash-tool/Windows-path temp-file unreliability, different manifestation (stale read vs. failed write-back here).
- [[pre-post-race-recheck-must-be-unconditional-not-suspicion-gated]] — covers the *two-session* race variant of "why does ClickUp have a comment I didn't expect"; this doc covers the *one-session, self-caused* variant of the same symptom.
- [[curl-put-vs-post-silent-default-clickup-status-update-1002]] — another curl/ClickUp-API footgun in the same family of "the call looked wrong but the API did something you didn't expect."

## Actionable Takeaways

- A missing/unreadable `curl -o` response file is evidence the *local read-back* failed, not that the *remote call* failed — verify via a fresh GET before retrying, especially before retrying with a different tool.
- Never pass a `/c/...`-style MSYS path as a substring inside a quoted script argument to a native binary (`python -c "...open('/c/temp/x')..."`, likewise `node -e`) — it will not be auto-translated the way a bare `/c/...` argument to a directly-invoked native binary (e.g. `curl -o /c/temp/x`) often is. Use the native `C:/...` form inside any embedded script string.
- On this host specifically, prefer PowerShell `Invoke-WebRequest`/`Invoke-RestMethod` over Bash `curl -o` + Python read-back for ClickUp POST/PUT calls where you need to trust the response — it proved reliable throughout this session while the Bash/Python path-conversion mismatch did not.
