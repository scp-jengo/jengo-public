---
title: paramiko exec_command over Windows SSH mangles backslash-containing paths via Python string escapes — use -EncodedCommand
source: task 3308 (WhatsApp bridge, a client uptime-check monitor-feed review), 2026-09-17
type: pattern
date_integrated: 2026-09-17
tags: [ssh, paramiko, windows, powershell, review-protocol, zero-tolerance-rule-4]
relevance_to_jengo: prevents wasted round-trips and false "file not found" diagnoses when SSHing into a Windows box (paramiko-only per zero-tolerance rule 4) to verify a deployed script
---

# paramiko + literal Windows paths in a PowerShell one-liner: two independent ways to get mangled

## Core Claims

1. When building a PowerShell command string in Python to send via
   `paramiko.SSHClient().exec_command(cmd)`, a literal Windows path like
   `"C:\scripts\a client-uptime-check.ps1"` embedded in a normal (non-raw) Python string is
   silently corrupted: `\s`, `\b`, `\l`, `\t`, etc. are Python escape sequences. `\s`/`\l`/`\t`
   just emit a `SyntaxWarning` and pass the two characters through unchanged — but `\b` is a
   **valid** Python escape for backspace (0x08). `"C:\scripts\a client-uptime-check.ps1"` becomes
   `C:\scripts` + BACKSPACE + `ugatti-uptime-check.ps1`, and PowerShell receives a literal
   backspace byte in the middle of the path string, producing `PathNotFound` / `Illegal
   characters in path` errors that look exactly like the file genuinely doesn't exist at that
   path. Confirmed: `C:\scripts\a client-uptime-check.ps1` and `C:\logs\a client-uptime.log` both
   mangled this way in the same session.
2. Switching to forward slashes (`C:/scripts/...`) avoids the Python-escape trap, but a SECOND,
   independent problem remains: nested quoting through `exec_command` on a Windows OpenSSH
   server. The remote shell there is `cmd.exe` (not bash), and a command built as
   `powershell -Command \"...\"` with embedded `\"` inside a Python raw string does not survive
   paramiko → sshd → cmd.exe → powershell.exe's four layers of re-tokenizing cleanly — the
   command frequently just prints back as literal text instead of executing (confirmed: several
   `-Command \"...\"` attempts echoed the command string itself rather than running it).
3. **The fix that sidesteps both problems at once:** base64-encode the PowerShell script as
   UTF-16LE and invoke `powershell -NoProfile -EncodedCommand <base64>`. This needs zero quote
   escaping at any layer (no `"`, no `\`, no nested `-Command` string) and is immune to the
   Python-string-escape trap since the path lives inside a plain Python string that gets
   `.encode('utf-16-le')`'d, never re-embedded into a quoted shell string:
   ```python
   import base64
   encoded = base64.b64encode(ps_script.encode('utf-16-le')).decode('ascii')
   cmd = f"powershell -NoProfile -EncodedCommand {encoded}"
   client.exec_command(cmd)
   ```
4. Minor side-effect to expect, not a failure: `-EncodedCommand` output on stderr often includes
   a `#< CLIXML` progress-stream wrapper (`"Preparing modules for first use."`) — this is normal
   PowerShell remoting-format noise, not an error; check stdout for the actual result and only
   treat stderr as a real problem if it contains an actual exception message.

## Applies To

Any zero-tolerance-rule-4 (paramiko-only, no plaintext-password SSH clients) verification session
against a Windows server — this recurs on every prod-server-only script task (WhatsApp bridge,
a client Insights uptime scripts, any `C:\scripts\*.ps1` not tracked in a repo) where the agent
needs to grep/hash/tail a live file to confirm a PR's deployment claim.

## Reuse

When SSHing into a Windows box via paramiko to run a PowerShell check with any file path in it,
skip straight to the `-EncodedCommand` pattern above rather than iterating through
forward-slash-then-quote-escaping attempts — it is strictly more robust and costs nothing extra
to set up.
