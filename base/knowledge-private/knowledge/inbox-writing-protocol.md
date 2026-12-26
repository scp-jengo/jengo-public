---
id: inbox-writing-protocol
tags: [protocol]
domain: inbox
---
# Inbox Writing Protocol — for-the owner.md

**Discovered:** 2026-04-28 (dashboard bug fix session)
**Status:** ACTIVE — encode in every agent prompt that writes to the inbox

---

## File Structure (INVARIANT — never change this)

```
# For the owner

Items die Jengo voor jou klaar heeft gezet. Nieuwste bovenaan.

---

## Ongelezen

[entries here — newest first]

---

## Gelezen

[archived entries — newest first inside this section]
```

There is exactly **ONE** `## Ongelezen` header and exactly **ONE** `## Gelezen` header.
The dashboard parser relies on this structure for counting and displaying unread items.

---

## How to Add an Entry (CRITICAL)

**DO NOT add a new `## Ongelezen` header.** It already exists. Adding one creates a second marker
inside the `## Gelezen` section on the next mark-read cycle, which inflates the unread count
permanently and breaks the dashboard display.

**Correct method — insert AFTER the existing `## Ongelezen` line:**

```markdown
## Ongelezen

## 2026-04-28 14:30 -- Title of insight / one-line description

Body of the entry. Be concise. the owner reads these in a dashboard widget.

-> `jengo-knowledge-private/knowledge/relevant-file.md`

---

## Gelezen
```

**Entry format:**
```
## YYYY-MM-DD HH:MM -- Title / short description

[2-5 sentence body — what was found, why it matters, what changed]

-> `path/to/knowledge/file.md`
```

---

## What Belongs in the Inbox

Only things genuinely worth the owner's attention:

- Structural insights with new predictive power (physicist confidence ≥ 0.65)
- Synthesized knowledge documents that are ready to be read
- Actionable findings that require a decision from the owner
- Anomaly detections (QRNG, geopolitical, system state)

**Do NOT inbox:**
- Routine session completions
- Progress updates ("I worked on X today")
- Anything already documented in a knowledge file that the owner will find naturally

---

## Dashboard Behavior

- Dashboard polls `/api/the owner-inbox` every 2 minutes
- Shows title list (entry headers only, not full body)
- Badge count = number of `## ` entries between `## Ongelezen` and `## Gelezen`
- "Gelezen" button calls `/api/the owner-inbox/mark-read` which moves entries to `## Gelezen` section
- The mark-read endpoint also strips any stray `## Ongelezen` markers inside `## Gelezen`

---

## What Went Wrong (Root Cause)

**2026-04-28:** Dashboard showed inflated counts and "Gelezen" button appeared not to work.

Root cause: An entry write at some point added a `## Ongelezen` header instead of just an entry
under the existing header. This marker ended up at line 4828 inside the `## Gelezen` section.
The backend count loop re-enabled when it hit this marker, counting all the archived entries as
unread. `mark-read` only moved the first block, leaving the second `## Ongelezen` intact.
The count never reached zero after clicking "Gelezen."

**Fixed in JengoAGI `Program.cs`:**
- Count loop now uses `passedGelezen` flag — stops permanently at `## Gelezen`
- `mark-read` strips any stray `## Ongelezen` markers inside `## Gelezen` on each run
- Frontend now shows title list (entry headers) not raw markdown wall
