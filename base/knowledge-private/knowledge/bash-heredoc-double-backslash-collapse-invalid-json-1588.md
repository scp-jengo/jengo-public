---
name: bash-heredoc-double-backslash-collapse-invalid-json-1588
description: A Windows path written as C:\\projects\\x inside a Bash-tool heredoc (cat <<'EOF' > file) can land in the file with only a single backslash, producing invalid-JSON 400s on any curl POST/PUT that embeds it
metadata:
  type: project
---

Task 1588 (TaskManager refinement session, 2026-09-07): building a JSON payload file via
`cat <<'EOF' > /tmp/x.json` with a description field containing `C:\\projects\\taskmanager`
(intended as an escaped single backslash per JSON's `\\` rule) resulted in the actual file on
disk containing only `C:\projects\taskmanager` — a single backslash followed by `p`, which is
not a valid JSON escape. The `curl -X PUT --data-binary @file` call to the JengoWork API then
failed with a genuinely confusing error: `"'p' is an invalid escapable character ... $.description"`.
This is NOT the already-known MSYS `/tmp/` python-can't-see-it trap, and NOT the already-known
inline-`curl -d`-argv-UTF8-mangling comment bug, and NOT the description-PUT mojibake-corruption
bug (`jengowork-task-put-description-utf8-mojibake-task397.md`) — it is a distinct failure mode:
the JSON is genuinely malformed on disk before curl ever sends it, catchable by validating with
`python -c "import json; json.load(open(path))"` before sending (this caught it immediately —
`json.decoder.JSONDecodeError: Invalid \escape` at the exact reported column).

A `sed -i 's/A/B/'` attempt to patch just the one bad path in-place on the file also silently
failed to take effect (re-grepping afterward showed the pre-edit text unchanged) — don't trust an
in-place sed edit without re-grepping the result; re-authoring the file from scratch with the
Write tool was the reliable fix.

**Fix that avoids the whole class of bug:** don't put a literal Windows backslash path inside
ANY JSON string destined for a JengoWork/ClickUp description or comment field authored via a
Bash-tool heredoc — use a forward-slash path (`C:/projects/taskmanager`) instead, exactly as
already recommended generally for cross-platform paths. Also always validate a hand-built JSON
payload file with `python -c "import json; json.load(open(...))"` before curling it, the same
discipline already used for the mojibake-check ("re-GET and eyeball for stray ??") — this check
is cheaper and catches a strictly larger class of malformed-JSON bug before the API ever sees it,
not just non-ASCII mojibake.

See also: [[jengowork-task-put-description-utf8-mojibake-task397]],
[[taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43]],
[[write-tool-tmp-vs-bash-tmp-divergence]].
