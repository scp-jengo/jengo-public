---
title: Python text-mode file writes on Windows silently reintroduce CRLF into an LF-only file, exploding a 5-line edit into a 700-line diff
source: task 4150, jengo-agi
type: pattern
date_integrated: 2026-09-30
tags: [python, line-endings, crlf, git-diff, windows, scripted-edit]
relevance_to_jengo: applies to any scripted (non-Edit-tool) modification of an existing repo file via python's open()/read/write on this Windows host
---

# Python text-mode writes silently flip LF files to CRLF, producing a stealth full-file diff

## Core Claim

Using `open(path, 'r', encoding='utf-8')` + `open(path, 'w', encoding='utf-8')` (Python's
default text mode) to programmatically insert an argument into several call sites across a
`.cs` test file — a routine "add one parameter to every call of this method" mechanical edit —
silently converted the WHOLE FILE from LF-only to CRLF line endings on write, because Python's
text-mode translates `\n` to `os.linesep` (`\r\n` on Windows) unless `newline=''` is passed. `git
diff --stat` then reported ~700 changed lines for what was logically a ~5-line edit across two
files, since every single line's ending changed even though its content didn't. The repo's own
line-ending convention is inconsistent file-by-file (some `.cs` files are LF-only, some are
CRLF) — there is no `.gitattributes` normalizing it — so this isn't detectable by "the repo uses
X convention," only by checking the SPECIFIC file's existing endings before writing.

## Key Concepts

- **Text mode ≠ content mode.** Python's `open(..., 'r')`/`open(..., 'w')` without `newline=''`
  performs universal-newline translation on both ends: read normalizes any `\r\n`/`\r`/`\n` to
  `\n` in the string you get; write re-expands `\n` to the platform's native line separator on
  write. On Linux/Mac this round-trips invisibly (native separator is already `\n`); on Windows
  it silently reintroduces `\r\n` even when the source file never had any.
- **A 700-line diff for a 5-line change is not caught by a build/test pass** — the tests still
  pass (content is byte-for-byte correct at the character level, only line terminators changed),
  so `dotnet build`/`dotnet test` gave no signal. The only thing that catches it is actually
  looking at `git diff --stat` (or the raw diff) before committing and noticing the line count is
  wildly disproportionate to the edit's real scope.
- **This is a DIFFERENT failure mode than the previously-documented Python gotchas** in this
  knowledge base (`python -c "json.dump(...)"` SyntaxError leaving a stale file, the `/tmp`
  MSYS-path trap) — those corrupt or misdirect CONTENT; this one corrupts only line-ending
  metadata while leaving content perfectly correct, which is exactly why it's easy to miss: the
  file "looks right" when read back and the tests pass.

## Mechanism / How it was caught

`git commit` succeeded normally; `git show --stat HEAD` afterward showed two test files with
line counts (707, 561) wildly larger than their actual file size (a few hundred lines each) for
what should have been small targeted edits. Confirmed root cause with:
```python
data = open(path, 'rb').read()
print('CRLF count:', data.count(b'\r\n'))
print('LF-only count:', data.count(b'\n') - data.count(b'\r\n'))
```
run on both the working copy (showed CRLF) and `git show <prior-commit>:<path>` (showed LF-only)
— the mismatch confirmed the write, not the original file, introduced CRLF.

## Implications for Jengo

- **Prefer the `Edit` tool over a Python script for any edit to an existing tracked file** — it
  operates on exact string matches and never touches line-ending bytes it wasn't asked to. This
  was already the documented preference for OTHER reasons (heredoc/backslash mangling,
  `json.dump` SyntaxError-then-stale-file); line-ending corruption is a THIRD, independent reason
  to reach for `Edit` first and treat a Python read-modify-write script as the fallback, not the
  default, whenever the target is an existing repo file (a python script writing a brand-new
  file, or output that's never diffed against a prior version, is unaffected).
- **If a Python script must write an existing text file, always open both ends with
  `newline=''`** (or open/write in binary mode with an explicit line-ending policy) so the
  file's existing line endings pass through unchanged — this is the fix, not "don't use Python."
- **Before committing any scripted edit to an existing file, run `git diff --stat` on exactly
  that file first** and sanity-check the line count against the edit's real scope — a
  wildly disproportionate count is the only symptom, and it doesn't show up in a build or test
  run. Confirmed cheap to fix after the fact: normalize back with
  `open(path,'rb').read().replace(b'\r\n', b'\n')` written back in binary mode, verified with a
  content-unaffected re-diff against the pre-change commit.

## Connections to Existing Knowledge

- [[jengowork-heredoc-backslash-json-collapse-1588]] and the `python -c "json.dump(...)"`
  SyntaxError-then-stale-file pattern — same theme (Python scripting on this Windows host has
  sharp edges around text encoding/line handling), different specific failure.
- [[write-tool-tmp-vs-bash-tmp-divergence]] — same theme, different mechanism (path resolution,
  not line endings).

## Actionable Takeaways

- Default to `Edit` for existing-file changes; treat a Python read-modify-write script as a
  fallback that needs `newline=''` on both `open()` calls when used on Windows.
- Run `git diff --stat` on the specific file(s) touched by any scripted edit before committing,
  and treat a disproportionate line count as a hard stop, not a curiosity.
