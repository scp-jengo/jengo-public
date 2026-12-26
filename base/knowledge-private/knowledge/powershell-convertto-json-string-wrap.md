---
title: PowerShell ConvertTo-Json silently wraps string values, corrupting ClickUp PUT description
source: Task 869cyq5yq refinement session (2026-04-18)
type: tooling-pitfall
date_integrated: 2026-04-18
tags: [powershell, clickup, json, tooling, windows]
relevance_to_jengo: clickup-refinement skill's JSON-build step on Windows breaks silently unless an alternative to PowerShell is used
---

# PowerShell 5.1 ConvertTo-Json string-wrap breaks ClickUp description PUT

## Core Claims

1. On Windows PowerShell 5.1, `@{ description = (Get-Content -Raw file.md) } | ConvertTo-Json -Compress` can emit `{"description":{"value":"..."}}` instead of `{"description":"..."}`.
2. ClickUp's `PUT /api/v2/task/{id}` accepts that payload (HTTP 200) but silently stores an **empty** description — the nested object is treated as "no string provided."
3. A verifying GET immediately after will show `"description":""` even though the PUT returned 200 OK with the task body reflected back.
4. Additionally, `[System.IO.File]::WriteAllText(path, json, [System.Text.Encoding]::UTF8)` writes a UTF-8 BOM, which further confuses downstream curl `--data-binary @file` consumers that are not BOM-tolerant.
5. Mojibake risk: PowerShell 5.1's default output encoding re-encodes em-dashes (`—`) to `â€”` when the source is UTF-8 but PowerShell assumes Windows-1252.

## Key Concepts

- **Silent empty-string PUT**: the worst failure mode — no error, no warning, just a vanished description.
- **String-wrap**: PowerShell's Get-Content -Raw returns a string that, in some hashtable serializations, ConvertTo-Json treats as an object with a `value` property.
- **BOM-tainted JSON**: UTF-8 BOM prefix (`EF BB BF`) at byte 0 makes many strict JSON parsers reject the body or strip the leading byte and produce garbage.

## Architecture / Mechanism

clickup-refinement skill Phase 4 tells us to build a JSON payload file and send it with `curl --data-binary @file`. The skill doesn't prescribe HOW to build the JSON on Windows. The obvious choice (PowerShell) is wrong because of the above.

Observed sequence:
1. `Get-Content -Raw` returns the markdown body.
2. `@{description=$md} | ConvertTo-Json` wraps the string as `{value: ...}` object.
3. `WriteAllText(..., UTF8)` adds BOM.
4. `curl --data-binary @file` sends it. ClickUp returns 200.
5. Verifying GET shows `"description":""`.

## Implications for Jengo

- The clickup-refinement skill's Phase 4 is Windows-hostile by default. Any future agent following the skill verbatim with PowerShell will burn a cycle debugging an empty-description task.
- Whenever an agent builds a JSON payload on Windows, prefer **Node.js** (`node -e "...JSON.stringify(...)..."`) — it's the available alternative that correctly serializes strings and writes UTF-8 without BOM.
- Always run a verifying GET after a description PUT and parse `description.length` — do not trust HTTP 200 alone.

## Connections to Existing Knowledge

- `concurrent-agent-tmp-collisions.md` — same class of silent-corruption hazard in the /tmp namespace; both motivate careful payload construction on Windows.
- clickup-refinement skill pitfall #2 ("Inline JSON escaping breaks on backticks") is adjacent but doesn't cover this case.

## Actionable Takeaways

1. Replace PowerShell-based JSON construction in Jengo agent flows with Node.js one-liners.
2. After every description PUT, GET the task and assert `description.length > 0` before treating the refinement as complete.
3. Update `jengo-system-private/skills/clickup-refinement.md` pitfalls list with this finding (done in the same session).

## Knowledge Graph Additions

- node: `powershell-5.1-convertto-json-wrap-pitfall`
- edge: `corrupts → clickup-task-description-put`
- edge: `mitigated-by → node-jsonstringify`
- edge: `mitigated-by → verify-get-after-put`

## Addendum (2026-08-06, task 869eemy7z)

The mojibake failure mode (Key Concept #5 above) is worse than previously documented in two ways, both confirmed live in production ClickUp data:

1. **The corruption reaches task CREATION (`POST /task`), not just description PUT updates.** Task 869eemy7z was created earlier the same day by a prior session (self-authored follow-up from splitting 869eemact). Its stored `description` contained three literal `U+FFFD` (�) replacement characters exactly where em-dashes (`—`) should have been. This confirms the encoding hazard isn't specific to the PUT-update code path this doc originally described — any write path that round-trips an em-dash through a lossy encoding step (PowerShell 1252-assumption, or any non-UTF-8-safe intermediate) can corrupt it, at creation time or update time.
2. **`description.length > 0` (the doc's own recommended check, Actionable Takeaway #2) does NOT catch this.** A `U+FFFD` replacement character is a valid single character — the corrupted description had its full expected length (2326 chars), correct Markdown structure, all sections present. The only way to detect it was eyeballing the rendered text and noticing "�" where punctuation should read naturally, then confirming programmatically with `'�' in description`.
3. **The corruption is unrecoverable from the stored data.** Once ClickUp stores a literal replacement character, the original em-dash (or whatever byte sequence produced it) is gone — there is no decode-back. The only fix is re-authoring the affected text from scratch (in this case, from the still-available original task prompt / session memory that had the correct text) and re-PUTting.

**Stronger verifying check (supersedes Takeaway #2 for any text containing em-dashes or other non-ASCII punctuation):** after every description PUT (and, if ever verifying an old/inherited description, on any GET), assert `!description.includes('�')` in addition to `description.length > 0`. If found, treat it as data loss requiring manual re-authoring, not a re-encode-and-retry.

**Practical mitigation:** prefer plain ASCII (` - ` instead of `—`) in ClickUp descriptions generated by any Windows-side tool in this pipeline (PowerShell, and apparently also whatever produced the original POST in this incident) rather than relying on em-dash round-tripping to survive every write path correctly. This sidesteps the whole encoding-fragility class rather than chasing each new corruption entry point.
