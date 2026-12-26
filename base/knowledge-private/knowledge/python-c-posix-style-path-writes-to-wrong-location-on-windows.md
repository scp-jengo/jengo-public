---
title: A python -c script writing to a /c/temp/... path silently succeeds but writes nowhere findable via bash
task: JengoWork task 477 (taskmanager)
date: 2026-08-22
---

## What happened

While posting a ClickUp/JengoWork comment for task 477, this one-liner ran without error:

```bash
python -c "
import json
with open('/c/temp/comment_477_start.json','w') as f:
    json.dump({'comment_text': '...'}, f)
print('ok')
"
```

It printed `ok`. The very next `ls -la /c/temp/comment_477_start.json` (via the Bash tool)
reported `No such file or directory`.

## Root cause

The Bash tool runs Git Bash (MSYS), which transparently rewrites POSIX-style paths like
`/c/temp/...` to `C:\temp\...` for programs it launches *as arguments on its own command
line* (this is MSYS's automatic path-conversion layer for argv). But `python -c "...open('/c/temp/...)..."`
buries the path *inside a Python string literal*, not as a bare command-line argument — MSYS
has no way to rewrite text living inside another program's `-c` source string. `python.exe`
is a native Windows binary with no POSIX path emulation of its own, so it resolves
`/c/temp/foo.json` as an absolute-from-current-drive path: `<cwd's drive>:\c\temp\foo.json`
(e.g. `C:\c\temp\comment_477_start.json`, a real but different, usually-nonexistent-parent
directory) — succeeding without error because `open(..., 'w')`'s only requirement is that
the *parent directory* exist, and on this host `C:\c\` happened not to, though on a host
where it did exist the write would succeed there instead, equally invisibly.

This is a **different, more insidious failure mode** than the already-documented
curl-argv-UTF8-mangling gotcha: that one fails loudly (HTTP 400 from a malformed body).
This one succeeds silently and writes the file to the wrong place — the only symptom is a
"file not found" on the *next* command that tries to read it back, which reads as a
plausible race/typo rather than a systemic path bug, unless you already suspect it.

## Fix

Always use Windows-style paths (`C:/temp/...` or `C:\temp\...`) inside any string that a
non-MSYS-aware native binary (python.exe, most .NET/dotnet tools) will parse itself —
`/c/...` is safe ONLY as a literal bash command-line argument (`cat /c/temp/foo.json`,
`curl -o /c/temp/foo.json`), never inside a quoted script body passed to another
interpreter. `C:/temp/...` (forward slashes, drive letter) works identically for both bash
and Windows-native programs, so standardizing on it inside any embedded script avoids the
whole class of bug.

## Implication for Jengo

Whenever composing a `python -c "..."` (or PowerShell embedded script, Node `-e`, etc.)
that reads/writes a file, use `C:/...` paths in the embedded literal even when everything
else in the same shell command uses `/c/...`. After any such write, verify the file
actually landed via a plain bash `ls`/`cat` on the *same* path used inside the script
before trusting an `ok`/success print from the embedded interpreter.

See also [[shared-temp-post-result-collision-false-task-attribution]] and
[[taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43]] for other
members of this same "the shell tool's path/encoding translation doesn't reach where you
think it does" family.
