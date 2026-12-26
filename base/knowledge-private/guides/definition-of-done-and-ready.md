<!-- Source of truth: <github-org>/taskmanager docs/definition-of-done-and-ready.md (task 6088). This copy is stored here on the owner's request; refresh both files when the repo page changes. -->

# Definition of Done and Definition of Ready in JengoWork

Two per-board checklists enforce quality gates at critical points in the task lifecycle:
the **Definition of Ready** (DoR) at the end of refinement, and the **Definition of Done** (DoD)
at the acceptance step. Both use the same mechanism: a list of check rows, each targeting a lane
or lane kind, that are evaluated when a task enters that lane. A task that does not pass every
required row is refused with an HTTP 422 error.

## What each gate is for

| Gate | Fires when | Typical question answered |
|---|---|---|
| **Definition of Ready** | a task moves out of a refinement-kind lane forward | "Is this task described and priced well enough to start?" |
| **Definition of Done** | a task enters the done lane (the Acceptance step) | "Has the work been verified, reviewed and accepted?" |

Both gates block humans and agents alike. There is no agent-only bypass; the only bypass
is the admin-only skip-to-done shortcut (audited, counts as an override). Advisory rows
(Required = false) appear in the checklist panel with their pass/fail state but never block a move.

## Default rows on a new board

Every new v2-generation board (one with a `prioritization backlog` lane) is seeded with:

**DoR (refinement exit)**
- `has_description` at the refinement boundary (task must have a description)
- `has_quoted_cost` at the planned lane (task must have a quoted cost before entering the sprint)

**DoD (done lane)**
- `has_merged_version` - a merged PR has been recorded (non-code tasks are exempt; see below)
- `has_review_confidence` - review confidence has been set
- `has_test_confidence` - test confidence has been set
- `human_acceptance_given` - a human has approved the result

Legacy-template boards (those without a `prioritization backlog` lane) are never seeded and
never fenced. The gates do nothing on them unless rows are added manually.

## Non-code tasks and `has_merged_version`

A research, design, documentation or admin task never ships through a pull request. The
`has_merged_version` row passes when **any** of these holds:

- The task's `task_type` is set to `non-code` (explicit declaration wins).
- The task is `auto` (the default) and nothing on it points at code: no linked PR, no branch
  reference, no GitHub PR URL in the description or comments. Auto-detect is fail-closed: a
  single piece of code evidence makes the task code.
- The board's `VersionTrackedTaskTypes` setting does not include the task's effective type.

An agent cannot mark a task non-code when it carries code evidence. A human can.

## Configuring the checklists

Read access needs any board access; write access needs the Full level.

**Via the board settings dialog** (Lane settings tab): add, edit or remove rows for any lane.

**Via the API:**
- `GET /api/boards/{id}/dor-items` and `GET /api/boards/{id}/dod-items` list the rows.
- `POST /api/boards/{id}/dor-items` / `dod-items` adds a row.
- `DELETE /api/boards/{id}/dor-items/{rowId}` / `dod-items/{rowId}` removes a row.
- `PATCH /api/boards/{id}/dor-items/{rowId}` / `dod-items/{rowId}` edits a row.

## Machine-checkable types

| Check type | Passes when |
|---|---|
| `has_description` | the task has a non-empty description |
| `has_quoted_cost` | the task has a quoted cost set |
| `has_merged_version` | a merged-in version or merge commit is recorded (with non-code exemption) |
| `has_review_confidence` | review confidence has been recorded on the task |
| `has_test_confidence` | test confidence has been recorded on the task |
| `human_acceptance_given` | a human has given a positive acceptance verdict |

Items without a check type are manual. They never pass automatically and block a move like any
required row. Use them for things a machine cannot verify: "documentation updated", "release
notes written", "deployment process confirmed".

## The "none configured" fences

On a v2-generation board:

- **Zero DoR rows**: a task cannot leave refinement forward (`missing: ["dor_items"]`).
- **Zero DoD rows**: a task cannot enter the done lane (`missing: ["dod_items"]`).

Advisory rows count as configured. Boards migrated from the legacy template to v2 are not
seeded automatically and will hit both fences until rows are added.

## JengoKnowledge integration

When a board is linked to a JengoKnowledge project, its DoR and DoD rows are stored as
documents in that project as well as in the database:

| Document | Path in the JK project |
|---|---|
| Definition of Ready | `definition-of-ready.md` |
| Definition of Done | `definition-of-done.md` |

These documents are created automatically when the board is created. A background service in
JengoWork polls the JK project every 60 seconds and updates the live gate rows when either
document's version changes. **Editing the document in JengoKnowledge therefore changes the
gate behaviour within about a minute**, without a deploy or a database edit.

The document format uses a fenced rules block:

```markdown
# Definition of Done

These rules must be satisfied before a task can be marked as done.
Edit this document to change the gate behaviour (changes take effect within about a minute).

` ` `rules
type=dod|check=has_merged_version|required=true|target_lane_kind=done|description=Merged in version is recorded
type=dod|check=has_review_confidence|required=true|target_lane_kind=done|description=Review confidence is set
type=dod|check=has_test_confidence|required=true|target_lane_kind=done|description=Test confidence is set
type=dod|check=human_acceptance_given|required=true|target_lane_kind=done|description=A human has accepted the result
` ` `
```

(Remove the spaces inside the backtick fences; they are shown here to prevent rendering.)

A parse error keeps the last good copy and surfaces an error banner on the board view.
A JengoKnowledge outage never blocks lane moves: the gate falls back to the database rows.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Move blocked with `missing: ["dor_items"]` | Board has zero DoR rows | Add at least one DoR row in Lane settings |
| Move blocked with `missing: ["dod_items"]` | Board has zero DoD rows | Add at least one DoD row in Lane settings |
| Non-code task blocked by `has_merged_version` | `task_type` is `auto` with code evidence attached | Set `task_type` to `non-code` on the task panel |
| JK-linked board ignores document edits | Polling error or parse error | Check the board's error banner; verify `KnowledgeApi:AdminKey` is configured |
