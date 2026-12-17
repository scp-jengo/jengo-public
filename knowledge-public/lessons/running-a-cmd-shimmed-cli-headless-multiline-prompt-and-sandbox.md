---
title: Driving a Node-installed CLI from a script on Windows: .cmd shims cut multi-line arguments; sandboxes may not start in service sessions
type: pattern
tags: [windows, cmd-shim, subprocess, sandbox, headless, testing]
---

# Two traps when running an agent CLI headless on Windows

## 1. A multi-line prompt as an argument: the agent only sees line 1

npm-installed CLIs resolve to a `.cmd` shim, and `cmd.exe` ends an argument at its first newline. `subprocess.run([cli, "exec", "line1\n\nTASK ..."])` delivers only `line1`. The session answered "no open tasks" and the test reported failures that looked like model problems. It took four runs to see.

Fix: pass the prompt on stdin (`cli exec ... -` with `subprocess.run(..., input=prompt)`). This applies to any `.cmd`-shimmed CLI. Also drop "report READY and await instructions" from headless kickoffs: nobody can reply, so the session just ends.

## 2. A workspace-write sandbox may not start under a non-interactive service session

Every command the agent ran failed with "blocked by policy" or process-creation errors, and the agent reported a startup block. With the full-access sandbox mode the same session ran. An end-to-end test on such a host then needs full access, and isolation comes only from a scrubbed environment (throwaway HOME, minimal PATH, no tokens) plus an after-the-fact audit of commands. State that limit in any report.

## Smaller things from the same run

- A path audit that regex-matches `c:/program files/...` stops at the space; commas glue PowerShell path lists together.
- Python `open(p, 'w')` on Windows rewrites LF files as CRLF, producing a huge phantom diff. Patch repo files in binary mode.
