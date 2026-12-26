# Retyping PHP source inside a Python string literal silently corrupts regex escapes and UTF-8 bytes

## Context
JengoWork task 1325 (example.com, board 1, sibling of [[wp-raw-content-meta-description-extraction-pattern-1322]]):
building an FTP surgical live-patch (see
[[ownernl-surgical-patch-live-drift-plus-wpjson-seo-plugin-check-1090]]) for a new PHP
method in `seo-god`'s `class-schema-injector.php`. The natural approach — write the live file's
old/new method blocks as Python triple-quoted strings in a `python -c`/heredoc script, `.replace()`
the old block with the new one, upload the result — silently corrupted the patch on the first
attempt, with no error at any stage.

## What went wrong
The new method body (already correct, tested, and committed in the worktree) was **manually
retyped** into a Python string literal for the FTP-patch script instead of being read from the
verified file. Python interprets backslash escapes in a plain (non-raw) string literal at parse
time, before the string is ever compared against anything:
- `\b` (regex word boundary, e.g. `<form\b[^>]*>`) is Python's backspace escape (`\x08`) — the
  literal `\b` silently vanished from the resulting PHP source.
- `\1` (regex backreference, e.g. `</\1>` closing a `(script|style)` alternation group) is
  interpreted as an octal escape for a control character — `</\1>` became `</>`, a regex that no
  longer has a valid backreference and would never match a real `</script>`/`</style>` closing tag.
- `\xe2\x80\xa6` (the three raw UTF-8 bytes of the ellipsis character `…`, written this way because
  the source file used the actual UTF-8 character and it got retyped as an escape sequence) is
  interpreted by Python as **three separate Unicode code points** (U+00E2, U+0080, U+00A6), not
  three bytes of one code point — re-encoding that string as UTF-8 later produced mojibake (`â¦`)
  instead of the real ellipsis.

None of these were loud. `php -l` on the corrupted file still reported "No syntax errors detected"
— `</>#is` and a bare backspace character are both syntactically valid PHP/PCRE, they just don't
do what the source intended. The bug was only caught by (a) noticing Python's own
`SyntaxWarning: invalid escape sequence '\s'` on an unrelated line during the build step, which
prompted a byte-level `grep`/hexdump check of the output rather than trusting it, and (b) actually
diffing the corrupted regex lines against the known-good worktree file.

## Fix
Never retype verified source into a second language's string literal. Extract the exact bytes
from the already-tested file and splice them programmatically instead:
```python
with open(worktree_path, 'r', encoding='utf-8') as f:
    worktree = f.read()
start_idx = worktree.index(unique_start_marker)   # marker text, not the whole retyped block
new_block = worktree[start_idx:-2]                 # slice the verified file's own bytes
patched = live_content.replace(old_block, new_block + "}")
```
This makes it structurally impossible for a target language's escape-sequence grammar (Python,
PowerShell, a shell heredoc, JSON) to reinterpret the source language's own syntax (PHP regex
metacharacters, UTF-8 literals). After building the patch this way, still re-verify before
uploading:
1. `php -l` on the patched file (necessary but NOT sufficient — this bug class is syntax-valid).
2. Run the SAME standalone test suite already written against the worktree file, pointed at the
   patched file instead (adjust its `require_once` paths) — this is what actually proves the
   patched bytes behave identically, not just parse.
3. Grep/hexdump the specific regex metacharacters and non-ASCII byte sequences the change
   introduces (`grep -n 'preg_replace' patched.php`, `python -c "open(...,'rb').read()[idx:idx+40]"`)
   and eyeball them, rather than trusting a text-mode diff (which can itself normalize or mask
   the exact corruption being checked for).

## Implications for Jengo
This applies to ANY cross-language patch-construction step, not just PHP-via-Python: PowerShell
here-strings retyping bash, JSON bodies retyping shell-quoted text, or a Node script retyping
Python. The general rule is **splice verified bytes, never retype them** — retyping re-parses the
source through a different escape grammar with no error signal when the two grammars disagree.

## Connections
- [[wp-raw-content-meta-description-extraction-pattern-1322]] — the sibling bug this session's fix
  was based on
- [[ownernl-surgical-patch-live-drift-plus-wpjson-seo-plugin-check-1090]] — the FTP
  surgical-patch workflow this gotcha was found inside
- [[jengowork-task-put-description-utf8-mojibake-task397]] — a different UTF-8 corruption bug
  (server-side mojibake on a ClickUp/JengoWork PUT), same *symptom* class (silent non-ASCII byte
  corruption) but an unrelated root cause (this one is a client-side Python string-literal parse
  step, that one is server-side storage) — worth cross-checking both when diagnosing any mojibake
