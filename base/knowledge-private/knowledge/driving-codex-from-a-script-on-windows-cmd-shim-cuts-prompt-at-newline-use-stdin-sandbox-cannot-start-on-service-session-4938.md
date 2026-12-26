---
title: Driving `codex exec` from a script on Windows - the .cmd shim cuts the prompt at the first newline (pass it on stdin); the sandbox cannot start in a service session
source: task 4938 (OSR-13 clean-environment install test, owner/jengo PR #4), 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [codex, windows, cmd-shim, subprocess, sandbox, headless, testing, osr]
relevance_to_jengo: any harness or agent that launches a Node-installed CLI (codex, claude, npm-installed tools) with a multi-line argument from Python/PowerShell on this host silently sends only the first line.
---

# Two traps when running Codex headless on this host

## 1. Multi-line prompt as an argument: the agent only sees line 1

`codex` resolves to a `.cmd` shim (npm global). `cmd.exe` ends an argument at its first newline, so `subprocess.run([codex, "exec", ..., "line1\n\nTASK ..."])` delivers only `line1`. The live OSR-13 session received just the launcher's one-line kickoff, answered "No open tasks" or "READY, awaiting instructions", and the test reported task failures that looked like model problems. Took four runs to see it.

**Fix:** `codex exec ... -` and send the prompt on stdin (`subprocess.run(..., input=prompt)`). Same applies to any `.cmd`-shimmed CLI. Also drop "...report READY and await instructions" from headless kickoffs - nobody can reply, the session just ends there.

## 2. workspace-write sandbox cannot start under a non-interactive service session

Under `workspace-write`, every command Codex runs (wrapped in pwsh) failed: `blocked by policy` / CreateProcess rejected (earlier sessions saw 0xC0000142 initialising PowerShell). The agent then reports "startup blocked, please paste BOOTSTRAP.md". With `--sandbox danger-full-access` the same session ran fine. So on this host an end-to-end Codex test needs `danger-full-access`; isolation then comes only from a scrubbed environment (throw-away HOME, minimal PATH, no tokens) plus an after-the-fact audit of the commands. State that limit in any report (docs/CLEAN_ENV_TEST.md does).

## Smaller things from the same run

- `codex` 0.153.4 rejects `--full-auto`; use `--sandbox workspace-write --ask-for-approval on-request`.
- A path audit that regex-matches `c:/program files/...` stops at the space; commas glue PowerShell path lists together; `AGENTS.md` existence probes in parent folders are context discovery, not access.
- Python `open(p,'w')` on Windows rewrites LF files as CRLF (a 1300-line phantom diff). Use binary mode when patching repo files.

Related: [[testing-a-generated-jengo-bat-by-bare-name-runs-the-host-launcher-no-default-cwd-in-exe-path-4939]], [[documentation-acceptance-claim-by-claim-rerun-plus-fresh-reader-agent-and-vendor-cli-flag-drift-osr-14-4939]].
