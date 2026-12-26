---
name: jengo-agi-no-shared-outbound-write-chokepoint-3075
description: jengo-agi has no single shared method for sending task title/description/comment text to JengoWork or ClickUp — any pipeline-level content check needs 6 separate edits
metadata:
  type: project
---

jengo-agi has TWO separate HTTP client classes talking to task trackers, each with its own
independent set of write methods, and no shared "send this text" chokepoint across either of
them:

- `Services/JengoWorkMonitor.cs` (talks to tasks.a client project.com): `CreateTaskAsync` (title+description,
  ~L115), `UpdateTaskDescriptionAsync` (~L381), `PostTaskCommentAsync` (~L425)
- `Services/ClickUpMonitor.cs` (real ClickUp mirror API): equivalent update (~L504), status-only
  update (~L571), comment post (~L592)

There is no existing text-sanitization/validation layer near any of these 6 call sites — the
only mitigation for the known UTF-8 curly-quote/em-dash mangling bug (see
`taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43.md` and
`jengowork-task-put-description-utf8-mojibake-task397.md`) is a prompt-level instruction telling
the dispatched agent to avoid non-ASCII punctuation, not code.

**Why this matters:** any future task asking for a pipeline-level check on outbound task/comment
content (language enforcement, PII scrubbing, length limits, profanity filtering, etc.) needs to
touch all 6 methods across both files, not one shared method — plan effort estimates and Done-when
checklists accordingly, and don't assume a quick single-file fix is possible just because the
prompt-instruction half of the same task is a one-line shared-const edit.

**How to apply:** when refining or reviewing a "make jengo-agi enforce/check X before sending"
task, check both `JengoWorkMonitor.cs` and `ClickUpMonitor.cs` for the relevant methods rather
than only the one the task happens to name — a fix applied to only one tracker's client will
silently miss the other.

See [[jengo-agi-viaproxyitemkey-anti-pattern-recurs-audit-whole-file-1742]] for the same
"audit-the-whole-file, not just the named location" lesson in a different jengo-agi context.
