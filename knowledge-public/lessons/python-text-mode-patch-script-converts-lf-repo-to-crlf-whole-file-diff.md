---
title: A Python read-modify-write patch script on Windows turns an LF repo into CRLF (whole-file diff)
type: pattern
---

# A Python read-modify-write patch script on Windows turns an LF repo into CRLF (whole-file diff)

Trigger: a throwaway script does `open(p, encoding='utf-8').read()` then `open(p, 'w', encoding='utf-8').write(s)` on Windows. Text-mode reading collapses CRLF to LF, and writing expands every LF to CRLF. In a repo committed with LF (`core.autocrlf=false`, `git ls-files --eol` shows `i/lf`), the file comes back CRLF. Nothing errors and the build passes, but `git diff --stat` shows the whole file replaced (thousands of lines) for a 10-line change. It was caught only because the diff stat looked absurd for the change size.

Cause: text-mode newline translation, not the editor. Files written with an editor tool stay LF; only the Python round trip flips them.

Fix: open with `newline=''` for both read and write so bytes pass through unchanged, or operate in binary mode. Always check `git diff --stat` before committing a scripted patch, and restore line endings on already-affected files.
