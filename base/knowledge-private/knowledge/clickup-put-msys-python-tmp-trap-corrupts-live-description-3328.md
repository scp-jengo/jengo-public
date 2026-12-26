---
name: clickup-put-msys-python-tmp-trap-corrupts-live-description-3328
description: Bash heredoc to /tmp + native-Python open('/tmp/...') read-back silently PUT a stale, unrelated task's description onto a live JengoWork task
metadata:
  type: project
---

During refinement of JengoWork task 3328 (a client Insights), a long description was
written with a Bash heredoc to `/tmp/desc.txt`, then read back into a JSON payload with
native Windows `python -c "open('/tmp/desc.txt')..."` for the PUT body. The PUT
succeeded (200 OK, `id` matched) but the returned `description` was a completely
unrelated task's content (a example.com SEO God hreflang ticket) — the `value`,
`effort`, and `intent_confidence` fields I sent DID land correctly, only the large
text field assembled via the scratch file was wrong.

Root cause: this is the MSYS-path trap already documented in
`jengo-system-private/CLAUDE.md`'s "MSYS-path trap" section and in
`write-tool-tmp-vs-bash-tmp-divergence.md` / `jengowork-put-payload-msys-tmp-trap-corrupts-live-task-3222.md`
— Git Bash's `/tmp/desc.txt` resolves to a real path under
`C:\Users\<user>\AppData\Local\Temp`, while native Windows Python's `open('/tmp/desc.txt')`
resolves the same string to a literal, durable, never-auto-cleaned `C:\tmp\desc.txt`.
That file already existed from an unrelated earlier session and was silently read
instead of the file Bash had just written — no error, no exception, a plausible-looking
200 response all the way through.

**Why this instance is worse than the previously-documented ones:** those were about a
verification READ picking up stale data (task 3222, a `[object Object]`-style
GET-response check). This one was a WRITE — the stale content was PUT onto a live task's
description field, actually corrupting shared state that a human or another agent could
have read before I caught it. The existing "verify id/name" guidance in CLAUDE.md's
Phase 1 section was not enough here — id and name matched perfectly (they were built
directly in the Python script, not sourced from the scratch file); only the large
content field silently diverged.

**Fix applied:** re-read the PUT response body immediately (not just checked for 200 OK)
and noticed the description text didn't match what was sent. Re-did the PUT using the
Write tool directly to an explicit `C:/projects/...json` path (bypassing both Bash `/tmp`
and native Python `open()` entirely), then re-verified with a fresh GET before moving
status.

**Generalized rule:** never chain a Bash-tool heredoc/file write into a native-Python
`open()` read across ANY path containing `/tmp/`, `/c/`, `/d/`, etc. — not just for reads
(the existing guidance), but especially before a WRITE/PUT to a live shared resource.
Prefer the `Write` tool for anything that must be read back by Python or curl
`--data-binary @path` — it always writes to the literal path given, no MSYS/native
divergence possible. If a Bash-written scratch file must feed a native tool, pipe it via
stdin (`cat file | python -c "..."`) instead of letting Python `open()` an ambiguous path.
After ANY PUT to a ClickUp/JengoWork task with a large assembled text field, diff a
recognizable substring of the INTENDED content against the PUT's own response body
before trusting it landed — not just the `id`/`name`/small numeric fields, which can
match even when the large field silently didn't.

See also: [[jengowork-put-payload-msys-tmp-trap-corrupts-live-task-3222]],
`jengo-system-private/CLAUDE.md` MSYS-path trap section.
