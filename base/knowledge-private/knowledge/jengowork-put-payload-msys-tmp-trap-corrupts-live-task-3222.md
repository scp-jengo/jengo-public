---
title: MSYS-tmp trap corrupted a live JengoWork task's description via a PUT (not just a misleading GET) - task 3222
source: task 3222 refinement session, 2026-09-11
type: discovery
date_integrated: 2026-09-11
tags: [msys-path-trap, jengowork, api, curl, python, tmp, data-corruption, verification]
relevance_to_jengo: extends the existing write-tool-tmp-vs-bash-tmp-divergence.md trap to a WRITE-side failure mode that actually corrupts live production data, not just a misleading read
---

# MSYS-tmp trap corrupted a live JengoWork task via PUT, not just a misleading GET

## Core Claims

1. The already-documented MSYS-path trap (`write-tool-tmp-vs-bash-tmp-divergence.md`) — native
   Windows Python's `open('/tmp/x')` resolving to literal `C:\tmp\x`, a different file than
   Bash's own `/tmp/x` — is not limited to the final payload file passed to `curl`. It equally
   corrupts an INTERMEDIATE scratch file used only to draft long text content.
2. During this session, `desc.txt` (a long refined task description, built and iteratively
   trimmed via several `cat <<'EOF' > /tmp/desc.txt` bash heredocs) was later read inside a
   Python payload-building script via `open('/tmp/desc.txt', encoding='utf-8')`. Because that
   `open()` call resolved to the literal, unrelated `C:\tmp\desc.txt` — a stale leftover file
   from a completely different prior session's task (a example.com SEO God ticket about
   `<html lang>` attributes) — the JSON payload built from it silently contained the WRONG
   description while the `name`/`value`/`effort` fields (which were hardcoded in the same
   Python literal, not read from the stale file) were correct.
3. The resulting `curl -X PUT` call **succeeded** (HTTP 200) and the response's `id` field
   correctly showed `"3222"` and even the `name` field was correct — only the `description`
   field's content was wrong. This is materially worse than every prior sighting of this trap:
   those were all misleading GET responses (a phantom READ); this was a genuine WRITE that
   persisted incorrect content to a live task in the shared JengoWork database, live for any
   other session/human to see until caught and fixed.
4. The existing CLAUDE.md verification rule ("assert `response.id` matches the requested task
   ID" / "verify the id/name/fields in any create/update response against what you actually
   sent") did NOT catch this case, because `id` and `name` genuinely matched. Only a check of
   the actual DESCRIPTION CONTENT (e.g. `grep`/substring check for an expected fragment,
   absence of an unexpected one) caught it.

## Key Concepts

- **MSYS-path trap:** native Windows `python.exe`'s `open()` never consults Git Bash/MSYS's
  mount table. Any `/tmp/...`, `/c/...`, `/d/...` style path is resolved as a literal
  (non-existent, or — worse — a real but unrelated) Windows path rooted at the current drive.
- **Silent field-level corruption:** unlike a total wrong-task swap (caught by an `id`
  mismatch), a partial corruption can leave routing fields (`id`, `name`) correct while a
  content field (`description`) is silently wrong — because different fields of the same PUT
  payload came from different sources (one hardcoded literal, one file read via the ambiguous
  path).

## Architecture / Mechanism

Session sequence that produced the bug:
1. `cat <<'EOF' > /tmp/desc.txt` (Bash tool) — writes to Bash/MSYS's real `/tmp` (a real,
   existing directory, NOT `C:\tmp`). Repeated 4x while trimming the description to fit a
   character cap; each `wc -c /tmp/desc.txt` (Bash) confirmed the correct, shrinking size —
   because Bash consistently reads its own correct `/tmp`.
2. A Python script does `with open('/tmp/desc.txt', encoding='utf-8') as f: desc = f.read()` —
   this resolves to literal `C:\tmp\desc.txt`, a directory Bash never wrote to and Python never
   validated against. `C:\tmp\desc.txt` happened to already exist from an unrelated, much older
   session (`example.com` SEO God ticket) and was silently read instead.
3. The Python script embeds this wrong `desc` into a JSON payload alongside CORRECT hardcoded
   `name`/`value`/`effort` fields (typed directly into the Python literal, not sourced from the
   file), and writes that payload to an explicit, correctly-resolved `C:/Windows/Temp/...` path.
4. `curl --data-binary @<that correct path>` sends the payload exactly as written — no further
   corruption occurs here, the damage is already baked into the JSON by step 2.
5. The PUT succeeds; the response's `id`/`name` look right; only `description` is wrong.

## Implications for Jengo

- The existing mitigation ("use one explicit `C:/tmp/s<taskid>/<name>.json` path for BOTH the
  writer and reader") is necessary but not sufficient — it only protects the FINAL payload
  file. Any upstream scratch/intermediate file feeding content INTO that payload (a long
  description drafted across multiple edits, a comment body, etc.) needs the exact same
  discipline: write and read it with the SAME tool (prefer never crossing Bash-write /
  Python-read for `/tmp`-style paths at all), or use an explicit `C:/...` path from the start.
- **Verification must check field CONTENT, not just `id`/`name`.** Extend the existing
  "assert response.id matches" rule: after any PUT/POST that assembles a payload from an
  intermediate file, grep the RESPONSE body for an expected substring unique to the intended
  content (and the ABSENCE of a substring that would only appear in stale/wrong content)
  before trusting the write landed correctly. This is cheap (one grep) and catches exactly the
  class of corruption that an `id`-only check misses.
- **Prefer avoiding native Python entirely for reading Bash-written scratch files.** Pipe the
  file's bytes to Python via stdin (`cat /tmp/desc.txt | python -c "import sys; ..."`) instead
  of having Python `open()` an ambiguous path — this sidesteps the trap structurally rather than
  relying on remembering to use an explicit path every time.
- Recovery in this session: caught via the field-content check on the PUT's own response,
  confirmed via a fresh GET, then corrected with a second PUT built by piping the correct file
  through Bash `cat` into Python's stdin (never `open()`), verified again via grep on the
  response before proceeding.

## Connections to Existing Knowledge

- `jengo-knowledge-private/knowledge/write-tool-tmp-vs-bash-tmp-divergence.md` — the original
  trap this extends (GET-side phantom).
- `jengo-knowledge-private/knowledge/clickup-phantom-jengo-web-payload-root-cause-stale-c-tmp-file-not-curl-or-cdn.md`
  — prior root-cause writeup for a stale-`C:\tmp` READ; this document is the WRITE-side sibling.
- `jengo-knowledge-private/knowledge/jengowork-task-create-put-concurrent-cross-contamination.md`
  (task 3065) — a DIFFERENT mechanism (genuine concurrent-session server-side contamination on
  create/update) producing a similar-looking symptom (wrong content on a PUT/POST response).
  Before assuming cross-session contamination on a future sighting, rule out the local MSYS-tmp
  trap first — it is fully within this session's own control and cheaper to verify.
- CLAUDE.md's Phase 1 "assert response.id matches" rule — this document proposes tightening it
  to also require a content-substring check for description-bearing writes.

## Actionable Takeaways

- Never build an API payload's text content by having native Python `open()` a path that was
  written by Bash (or vice versa) unless the path is an explicit `C:/...` (or fully-qualified
  Windows) path from the very first write. Pipe through stdin instead when a Bash-written
  scratch file must feed a Python script.
- After any PUT/POST assembling content from an intermediate file, verify the response contains
  an expected substring AND does not contain any substring that would only belong to unrelated
  content — not just that `id`/`name` match.
- If a corrupted write is found: re-GET to confirm current persisted state, rebuild the payload
  using the safe stdin-pipe method, re-PUT, and re-verify via the same substring check before
  moving on to further status/field changes on that task.

## Reconfirmed 2026-09-13, task 3376 (Jengo AGI, branch-reconciliation-scanner refinement)

Third confirmed occurrence in 4 days (2026-09-10 task 3065, 2026-09-11 task 3222, now this one) of
the same underlying trap, despite it already being documented prominently in both
jengo-system-private/skills/clickup-refinement.md (explicit Phase 1/3/4 warnings, the exact fix)
and jengo-system-private/CLAUDE.md's tools section. Root cause of THIS occurrence: the orchestration
prompt explicitly instructed "read the refinement skill document ... and follow its procedure" â€”
this session skipped that Read call and drafted/PUT the payload from general knowledge instead,
missing the skill's own stdin-pipe/TASK_ID-namespacing guidance entirely.

New detail worth adding to the existing writeup: `C:\tmp` on this host is not a single stale
leftover file â€” within one session, reading `C:\tmp\payload.json` returned TWO DIFFERENT pieces of
unrelated content at different points a few minutes apart (a Lango/IAM WebAuthn task, then a SEO
God example.com Dutch-hreflang task), meaning it is an actively-reused, ever-growing dumping
ground written by many different projects' sessions over time, not a single fixed poison file.
Confirms the mitigation must be "never touch a bare /tmp or /c path for anything feeding a PUT
payload" as an absolute rule, not "watch out for one known stale file."

Given three documented recurrences despite thorough prose documentation already existing in the
exact skill file that governs this workflow, prose alone has plateaued â€” the next effective lever
is a mechanical one (e.g. a pre-exec Bash-tool guard blocking `/tmp/` or bare `/c/` path literals
in commands that also contain `curl` and `--data`/`-d`/`PUT`), not another documentation pass. Not
implemented this session (would need the same enforcement-wiring fix Rule 24's addenda already
flag as an open gap for danger-patterns.json generally) â€” flagged here for whoever picks that up.

Recovery this session: safe pattern used was an explicit `C:/projects/_scratch_task<ID>` directory
(real Windows path, drive-letter rooted, no `/tmp` or `/c/` anywhere) for every read/write/curl
step, verified by round-tripping the payload through both `cat`+`python -m json.tool` (bash-side)
and a Python re-parse of the exact same file immediately before the `curl --data-binary @path`
call. Live task content was re-verified via a follow-up GET (not just trusting the PUT response)
before proceeding to the status transition.
