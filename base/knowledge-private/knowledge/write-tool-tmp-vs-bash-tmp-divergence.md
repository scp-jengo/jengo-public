---
title: Write tool `/tmp/` resolves to `C:\tmp\`, Bash `/tmp/` resolves to %TEMP% — divergent
source: 2026-04-18 refinement of ClickUp 869cyq5yc
type: pattern
date_integrated: 2026-04-18
tags: [orchestration, tooling, paths, windows, msys, claude-code-harness]
relevance_to_jengo: Bash-curl workflows that use `--data-binary @/tmp/file` after writing the file via the Write tool fail with `curl: option --data-binary: error encountered when reading a file`, because the file lives at `C:\tmp\file`, not at Bash-MSYS `/tmp/file` (`C:\Users\<user>\AppData\Local\Temp\file`).
---

# Write tool and Bash have divergent `/tmp/` resolution on this Windows box

## Core Claims
1. The Claude Code **Write** tool interprets a path starting with `/tmp/` as a literal Windows path `C:\tmp\…`. It creates `C:\tmp\` if missing and writes there.
2. The Claude Code **Bash** tool runs under Git-Bash/MSYS. MSYS resolves `/tmp/` to the POSIX temp mount, which on this machine is `C:\Users\<user>\AppData\Local\Temp\` (confirmed by `echo "$TEMP"` → `/tmp`; `find` in both locations).
3. Any handoff where one tool writes and the other reads with the literal path `/tmp/foo` fails: Write puts it in `C:\tmp\foo`, Bash looks at `C:\Users\<user>\AppData\Local\Temp\foo`, and nothing is there.
4. The failure mode is loud for curl (`--data-binary @file` → exit 26, "error encountered when reading a file"), but would be **silent** for any tool that treats a missing file as empty-string.

## Mechanism
- Write's path sandbox normalizer treats `/tmp/` as an absolute POSIX path and maps it to a Windows drive — without consulting MSYS's mount table.
- Bash's MSYS layer has its own mount: `/tmp` → `$TEMP` → `C:\Users\<user>\AppData\Local\Temp`.
- On most platforms these agree. On Windows with Git-Bash they don't.

## Cross-Tool Path Bridges That Do Work
| From tool | To tool | Path to use |
|---|---|---|
| Write → Bash (Windows) | both | `C:/tmp/foo` or `/c/tmp/foo` |
| Write → Bash (Windows) | POSIX-style for curl `@file` | `/c/tmp/foo` (MSYS converts) |
| Bash → Bash | stays in MSYS temp | `/tmp/foo` (but Write can't see it) |
| Bash → **Node** (windows-build node.exe) | Node only sees Win paths | `C:/tmp/foo` — `/c/tmp/foo` becomes `C:\c\tmp\foo` (ENOENT) |

**Node is not MSYS-aware.** This is the trap that bites refinement-skill pitfall #7. When `node -e "..."` is invoked from Bash, the `node.exe` process inherits the Bash environment but does its own path resolution. Forward-slash POSIX-style paths (`/c/tmp/X`) get interpreted as Win32 absolute paths anchored at the drive root → `C:\c\tmp\X`. Node never consults MSYS's `/c → C:\` mount. Confirmed 2026-04-27 with `node -e "fs.readFileSync('/c/tmp/869d2hctj_refined-body.md')"` → `ENOENT: open 'C:\c\tmp\869d2hctj_refined-body.md'`. Same command with `C:/tmp/869d2hctj_refined-body.md` works.

Safest rule: **pick one concrete Windows path and use it everywhere.** `C:/tmp/${TASK_ID}_${name}` is readable by Bash, curl `@file`, AND Node. `/c/tmp/...` works for Bash and curl but breaks Node. Use the Windows-style form to keep all three tools aligned.

## Implications for Jengo
- Orchestration skills that instruct "write JSON to `/tmp/body.json`, then `curl --data-binary @/tmp/body.json`" silently assume POSIX path unity. They break on Windows unless both steps pick the same concrete directory.
- The `clickup-refinement` skill (`jengo-system-private/skills/clickup-refinement.md`) currently uses `/tmp/…` in its example code. That works accidentally when everything runs through Bash, but fails the moment Write is the producer.
- Recommend updating skill examples to `/c/tmp/${TASK_ID}_refined-body.json` (or equivalent Windows-safe form).

## Connections to Existing Knowledge
- Extends `knowledge/concurrent-agent-tmp-collisions.md` (same directory problem, different failure axis — that one is producer/consumer racing; this one is producer/consumer **mis-locating**).
- Same family as the ZERO_TOLERANCE "never use bash ssh/scp on Windows — use paramiko" rule: Windows path semantics leak through tool surfaces that assume POSIX.

## Actionable Takeaways
1. For any skill with cross-tool file handoff on Windows, write paths as `C:/tmp/...` or `/c/tmp/...`, not `/tmp/...`.
2. After a Write, if the next step is Bash-read of the same path, add a `ls` / `test -f` check before the consumer command — the failure mode is fast to diagnose with one extra line, painful without.
3. Update `clickup-refinement.md` Phase 4 example to use `/c/tmp/${TASK_ID}_refined-body.json` for curl `@file`.
4. Update `clickup-refinement.md` pitfall #7 (Node JSON-build) to use `C:/tmp/${TASK_ID}_*` — Node ignores MSYS mounts so `/c/tmp/...` raises ENOENT.
5. Pattern: **curl/cat/awk → use `/c/tmp/...`. Node/python/dotnet → use `C:/tmp/...` or `C:\tmp\...`.** When both tools touch the same file in one skill, default to the Windows-style form because every tool understands it.

## Instance: PowerShell `Get-Content` on the wrong path is silent, and the downstream ClickUp PUT is (luckily) safe (task 869em0qqn, 2026-08-19)

Line 16's "silent for any tool that treats a missing file as empty-string" prediction has a concrete PowerShell instance: Bash wrote a refined-description draft to `/tmp/task_desc.txt` (→ real path `C:\Users\<user>\AppData\Local\Temp\task_desc.txt`), then PowerShell ran `Get-Content -Raw "C:\tmp\task_desc.txt"` (the Write-tool-style path) against a file that was never there. `Get-Content` on a missing path is a **non-terminating** PowerShell error — it prints an error line but does NOT stop the script — so `$description` was left `$null` and execution continued into `$body = @{name=...; description=$description} | ConvertTo-Json -Compress` and the `Invoke-RestMethod -Method Put` call, with no thrown exception anywhere.

**The lucky part:** ClickUp's `PUT /task/{id}` API treats a `null`/absent `description` field as "leave unchanged," not "clear it" — the response echoed back `description.Length` matching the ORIGINAL (pre-refinement) description exactly; only `name` (which was correctly populated) changed. Re-running with the description built as a native PowerShell here-string (`@'...'@`, no cross-tool file handoff at all) succeeded normally.

**Takeaway:** this specific failure mode (PowerShell `Get-Content` on a Bash-Write path mismatch) does not corrupt ClickUp task data even though it fails completely silently — but do not rely on that as a safety net. Prefer building multi-line PUT body content as a native PowerShell here-string in the same command as the `Invoke-RestMethod` call, skipping the cross-tool temp-file handoff entirely, whenever the content is being constructed by the same agent turn that sends it (which is the common case for ClickUp description PUTs). Reserve temp-file handoff for cases where a different tool must generate the content. After any PUT that used a variable sourced from a file read, sanity-check the response body's field length/content before assuming the write took — the API's silence on a null field is a ClickUp-specific mercy, not a general guarantee.

## Correction: the "lucky, no corruption" finding above did NOT hold on a repeat occurrence (task 869emue2q, 2026-08-20)

The exact same failure shape recurred: Bash wrote a refined-description draft with `cat > /tmp/foo.txt` (real path resolved via `cygpath -w` to `C:\Users\<user>~1.WIN\AppData\Local\Temp\foo.txt`), then PowerShell ran `Get-Content -Path "C:\tmp\foo.txt" -Raw` (the Write-tool-style path, which was never actually written there) as part of a combined `{name; description}` PUT body. `Get-Content` failed as a non-terminating error, `$desc` was left `$null`, `ConvertTo-Json` serialized it as `"description":null`, and `Invoke-RestMethod -Method Put` sent it.

**This time ClickUp did NOT leave the description unchanged — it cleared it to an empty string.** The PUT response's `description.Length` came back `0`, immediately visible because this session explicitly printed `$result.description.Length` right after the call (a habit worth keeping). Recovered live in the same session by re-reading the draft file from its real path (found via `cygpath -w /tmp/foo.txt`, not guessed) and re-PUTting just the `description` field; the follow-up GET confirmed the correct content was restored before the task was moved to `refined`.

**Revised takeaway — supersedes the "lucky" framing above:** ClickUp's handling of an explicit JSON `null` for `description` is not reliably "leave unchanged" — treat it as **undefined behavior that can destructively clear the field**, not a safety net, regardless of what any single prior instance showed. The mitigation is unchanged and now non-negotiable: build PUT bodies as native here-strings in the same command that sends them wherever possible, or gate any file-sourced value with `-ErrorAction Stop` / an explicit null/empty check before the PUT — and always verify `description.Length`/content in the PUT response before trusting a description write took effect, especially anywhere the value passed through a file read.

## Instance: native Windows `python.exe` invoked from Bash hits the identical divergence (task 869enmhw2, 2026-08-22)

Confirms the "Bash → Node" row generalizes to any non-MSYS-aware native Windows binary, not just Node. `curl -o /tmp/foo.json ...` (an MSYS binary) ran inside a Bash tool call and wrote successfully to the real MSYS temp mount. The very next line in the **same** Bash command, `python -c "json.load(open('/tmp/foo.json'))"`, raised `FileNotFoundError` — this machine's `python` resolves to a native Windows interpreter, not an MSYS/Cygwin build, so it does zero MSYS mount-table translation on `/tmp/...` and instead resolves it Win32-style to the current drive's root (`C:\tmp\foo.json`), which curl never wrote to. Identical failure shape to the documented Node case, just a different interpreter.

Two additional wrinkles surfaced this same session, both consistent with `concurrent-agent-tmp-collisions.md` rather than new mechanisms:
1. Re-running with a task-ID-namespaced filename under literal `/tmp/` (`/tmp/task_869enmhw2.json`) still failed the same way for the same path-translation reason — namespacing prevents the *collision* failure mode, not the *translation* failure mode; both fixes are needed independently.
2. Switching to a Windows-style path under the project working directory (`C:/jengo/projects/.tmp_review/task.json`, readable by both curl and python) worked immediately — but that directory turned out to already contain unrelated files from other concurrent sessions (`ar_bcc.html`, `footer.php`, a stray `repo/` clone, etc.), confirming the project working directory itself is shared across concurrent orchestration sessions on this host, not just `%TEMP%`. Namespace scratch files by task ID under a Windows-style path (`C:/jengo/projects/.tmp_review/${TASK_ID}_*`) to get both fixes at once, and don't assume an empty-looking shared scratch directory — `ls` it first.

## Instance: once the stray `C:\c\...` directory exists, the write becomes SILENT — no error at all (task 3204, 2026-09-10)

A repeat of the "Bash → native Windows python" divergence above (`open('/c/tmp/...')` → literal `C:\c\tmp\...`), but with a new wrinkle: this time the write did **not** raise `FileNotFoundError`. `python -c "open('C:/c/jengo/projects/task3204_payload.json', 'w')..."` (invoked with an MSYS-style `/c/jengo/projects/...` path while cwd had drifted mid-session) succeeded silently and printed a normal-looking char count, because `C:\c\jengo\projects\` already existed as a leftover directory from an **earlier** occurrence of this exact trap in a prior session (it already contained a stray `home_430_full.png` from unrelated work). Once that parent directory exists, every subsequent same-shaped mistake writes cleanly with zero error — the loud `ENOENT`/`FileNotFoundError` this doc's other instances rely on for fast detection only fires the *first* time a given stray path is used.

Caught only because the following `curl --data-binary @<same POSIX-style path>` failed loudly (`option --data-binary: error encountered when reading a file`, exit 26) — curl (MSYS-aware) correctly resolved the POSIX path to the real `C:\jengo\projects\...` location, which the python write had never touched. **The mismatch between two tools is still the tell — a python-only sanity check (re-`open()` the same mis-typed path and confirm content) would have falsely "confirmed" success, since python would consistently mis-resolve the same way both times.** Fix was the same as always: use an explicit `C:/...` path (not `/c/...`) for every native-Windows-binary (python/Node/.NET) file write, and verify the file exists at the real Windows path (`ls`/`Read`) before trusting a producer/consumer handoff, not just trusting the producer's own reported success.

**Actionable addition:** don't treat "the script printed a byte/char count with no traceback" as proof a python file write landed at the intended path on this host — a stray `C:\c\...` (or `C:\d\...`, etc.) directory tree can silently absorb the mistake once it exists once. Verify with `ls`/`Read` at the real intended path immediately after any python-side write that used a POSIX-style path anywhere in its construction.

## Instance: this trap was the whole "ClickUp phantom payload" saga (task 869eqp22v, 2026-08-27)

Four sightings over a month of a ClickUp fetch "returning another task's content with no error"
(869egbvqp, 869ejhr1k, 869ek3x2t, now 869eqp22v) were all `curl > /tmp/task.json` (-> `%TEMP%`)
followed by native Python `open('/tmp/task.json')` (-> `C:\tmp\task.json`, a scratch file left
on 2026-07-18). Same payload every time because it was the same file. Deleted the poison files.
See `clickup-phantom-jengo-web-payload-root-cause-stale-c-tmp-file-not-curl-or-cdn.md`.
Second lesson from the same session: a failed Python `assert` inside a Bash heredoc does NOT
stop a `;`-chained `curl --data-binary @file` PUT - it happily sent the previous attempt's
stale payload file. `rm -f` the payload before rebuilding, and chain with `&&`.
