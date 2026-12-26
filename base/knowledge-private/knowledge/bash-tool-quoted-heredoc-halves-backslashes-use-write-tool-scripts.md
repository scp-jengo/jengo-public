---
title: Bash tool - backslash pairs inside a quoted heredoc are halved (\\ becomes \), so Python patch scripts with Windows paths / escapes silently misbehave
source: task 3902 (jengo-cloud-workspace), 2026-09-24; three separate failures in one session
type: failure-mode
date_integrated: 2026-09-24
tags: [bash-tool, heredoc, backslash, python, windows, patch-scripts]
relevance_to_jengo: Every session that patches CRLF/Windows-path-heavy files with an inline `python - <<'EOF'` script can hit this; failures look like unrelated assertion or syntax errors.
---

# Symptom

Inside `python - <<'PYEOF' ... PYEOF` sent through the Bash tool (Git Bash on Windows, heredoc delimiter quoted so the shell should not touch it), doubled backslashes reach Python as ONE backslash:

- I wrote `s.replace('\\\\','\\')`; Python reported `SyntaxError: unterminated string literal` on `s.replace('\\','\')`.
- I wrote `"C:\\Users\\${u.name}"` as the text to find in a JS file (meaning two literal backslashes as in the JS source); the assertion `s.count(old)==1` failed with 0 and Python warned `invalid escape sequence '\j'` for the neighbouring `C:\\jengo-portal` - i.e. the script text had already been halved.
- `grep -cF '\\' file` behaved as if it searched for a single backslash.

The `.replace('\r\n','\n')` style escapes are fine (single backslash); the damage is only to `\\`.

# Why it is dangerous

The script does not always crash: a patch script that fails at `assert` leaves the file untouched (fine), but the NEXT command on a separate line still runs (I applied a docs patch whose text I believed I had just fixed). Nothing warns that the text differs from what I typed.

# Rule

For any patch/check script that contains backslashes (Windows paths, JS/regex escapes, `C:\\Users`), create it with the **Write tool** to `C:/temp/<task>_x.py` (raw triple-quoted strings inside, `r'''...'''`) and run `python C:/temp/<task>_x.py`. Never send it as an inline heredoc. When you need a literal backslash inside such a script and cannot avoid an inline command, build it with `chr(92)`. Then verify by reading back the changed lines (or a `repr()` of them), not by trusting the assertion counts.

Companion trap (already known): an odd number of single quotes in a quoted heredoc breaks parsing - see memory `bash-tool-heredoc-odd-single-quote-count-unexpected-eof`.

# Connections

- `knowledge/jengo-cloud-workspace-3902-param-outbox-action-runner-e2e-test-stacked-pr-payload-headroom.md`
- `knowledge/write-tool-tmp-vs-bash-tmp-divergence.md` (other Bash-tool/Windows path divergences)
