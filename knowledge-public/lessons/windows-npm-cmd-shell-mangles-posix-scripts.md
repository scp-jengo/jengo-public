---
title: On Windows, npm run uses cmd.exe even when called from bash
type: pattern
tags: [windows, npm, shell, ci]
---

# Windows npm always runs `npm run <script>` through cmd.exe

`npm config get script-shell` returning `null` means "platform default", which is `cmd.exe` on Windows, regardless of which shell invoked `npm`. Running `npm run size` from Git Bash, or inside `bash -c "..."`, does not change that.

## Symptom

A `package.json` script with POSIX-only syntax (`du`, `awk`, a bare `>` inside an awk expression, `&&` inside a quoted string) fails on Windows although the same body works in bash. cmd.exe reads a bare `>` as an output redirect, so `{if(s>250000){exit 1}}` is torn apart: awk gets a garbled program, and cmd.exe creates a stray zero-byte file named after the mangled redirect target (for example `250000){exit`). That file then shows up as untracked in `git status`.

## How to verify such a script on Windows

Do not trust `npm run` for it. Extract the body and run it through bash with the local binary path:

```bash
bash -c "./node_modules/.bin/vite build && du -sb dist/assets/*.js | awk '{s+=\$1}END{if(s>250000){exit 1}}'"
```

The script is not broken: it is correct for CI (`ubuntu-latest` runs npm scripts through `sh`). Document the Windows caveat rather than rewriting the script, unless local Windows execution is a stated requirement.

## Reuse

1. Before declaring a script broken after a Windows `npm run` failure, check for POSIX-only tools.
2. Re-verify through bash directly.
3. After any `npm run` on Windows, check `git status` for stray files with garbage names and remove them.
