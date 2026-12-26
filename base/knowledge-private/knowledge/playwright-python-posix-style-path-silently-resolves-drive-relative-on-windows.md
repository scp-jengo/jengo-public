# Bash-tool POSIX-style paths (`/c/temp/...`) silently resolve wrong when passed into native-Windows Python (Playwright screenshots, file writes)

**Source:** task 920 (JengoWork board 8, Coach OS)

## The problem

The Bash tool in this orchestration environment (Git Bash / MSYS on Windows) accepts and
displays paths in POSIX style: `/c/temp/foo.png` for `C:\temp\foo.png`. It's natural to reuse
that same path string inside a Python heredoc script run via the Bash tool
(`python /c/temp/script.py`, with `page.screenshot(path="/c/temp/foo.png")` inside it) — Bash
resolves `/c/temp/script.py` correctly (MSYS path translation applies to the argv passed to
`python.exe`), but **Python itself is a native Windows binary** with no MSYS path translation
layer. Windows path resolution treats a leading `/` with no drive letter as **drive-relative to
the current process's working drive** — so `/c/temp/foo.png` resolves to `<cwd's drive>:\c\temp\
foo.png`, i.e. a literal `c` subdirectory, not `C:\temp`.

## Why it's dangerous

`Path.write` / Playwright's `page.screenshot(path=...)` **does not error** on this — the parent
directory (`C:\c\temp\` in this case) may not exist and Playwright would then throw, but if
anything has ever created that directory before (or you `mkdir -p` it once, or Playwright itself
creates missing parent dirs — confirmed it does), every subsequent run silently succeeds and
writes to the wrong, easy-to-miss location. `ls /c/temp/*.png` (Bash, translated correctly)
then reports "No such file", which reads as "the screenshot was never taken" rather than "it's
one directory to the side" — actively misleading during debugging.

## Fix

When writing a Python script (via heredoc or Write tool) that will be executed with the native
Windows `python`/`python.exe`, always use Windows-style paths with a drive letter in string
literals passed to Python APIs — `"C:/temp/foo.png"` (forward slashes are fine, Windows accepts
them; just keep the drive letter) — never the bash-native `/c/temp/...` shorthand. This applies
to every Python call in this environment: `page.screenshot(path=...)`, `open(...)`,
`json.dump(open(...))`, etc. — not just Playwright.

If a screenshot/output file can't be found after a Python step that reported success, check
`C:/<bashletter>/<restofpath>` (e.g. `C:/c/temp/`) before assuming the step silently no-op'd.

## Generic principle

Any tool invocation that mixes a POSIX-translating shell (Bash/MSYS) with a native Windows
binary that does its own path parsing (Python, most compiled Windows tools) needs paths written
in the *consuming* tool's native format, not the *invoking* shell's. Don't assume path strings
are portable just because the shell that launched the process understood them.
