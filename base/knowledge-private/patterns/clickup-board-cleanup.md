# Pattern: ClickUp Board Cleanup

**First used:** 2026-07-20 (Team Projects board + Sales board)
**Context:** the owner is systematically cleaning old management and tracking boards. More boards will come.

---

## Step 0: Credentials scan — BEFORE anything else

```powershell
# Fetch all tasks with descriptions in one batch
$tasks = Invoke-RestMethod -Uri "https://api.clickup.com/api/v2/list/$listId/task?include_closed=true" -Headers $H
foreach ($t in $tasks.tasks) {
    $full = Invoke-RestMethod -Uri "https://api.clickup.com/api/v2/task/$($t.id)" -Headers $H
    if ($full.text_content -match 'wachtwoord|password|passwd|secret|token|bearer|smtp|api.key|apikey') {
        "CREDENTIAL FOUND: $($t.id) : $($t.name)"
    }
}
```

**Why first:** ClickUp trash is 30-day recoverable. A description must be scrubbed BEFORE the task is deleted — not after. If you delete first, the credential lives in the trash for another 30 days.

**Scrub:** `PUT /api/v2/task/{id}` with `description` replaced (remove the secret, keep context). Then delete.

---

## Step 1: Batch-fetch everything

Single call with `include_closed=true&subtasks=true`. Then fetch full task detail (including `text_content`) for each. Do not evaluate from titles alone — value is almost always in descriptions.

---

## Step 2: Categorize each task

| Category | Criterion | Action |
|---|---|---|
| **Migrate** | Has content + belongs on a different active board | Create on target board (copy description + migration note), delete original |
| **Park** | Has content + no active board, might resurface | Write to `jengo-knowledge-private/ideas/` or `operations/`, commit |
| **Close** | Reference card whose links are already in the project registry | POST comment "Archived YYYY-MM-DD, [reason]", set status to done |
| **Delete** | Empty, duplicate, or no recoverable value | DELETE — but credentials-scan first |

**Channel for parked ideas:** `ideas/` for product/feature concepts, `operations/` for infra context, `memory/` for client/lead context that should survive across sessions.

---

## Step 3: Migrate (if any)

When moving a task to another board:
- Copy the full description + append `---\nMigrated YYYY-MM-DD from '[source board name]' (original task {id}).`
- For tasks that had a meaningful status on the source board (e.g. "negotiation", "proposal"), add a one-line status note.
- Delete the original after confirming the new task was created (check `new_task.id`).

---

## Step 4: Verify

```powershell
$remaining = Invoke-RestMethod -Uri "https://api.clickup.com/api/v2/list/$listId/task" -Headers $H
"OPEN TASKS REMAINING: $($remaining.tasks.Count)"
$remaining.tasks | ForEach-Object { "$($_.status.status) - $($_.name)" }
```

Only "done" status tasks should remain. Open tasks = something was missed.

---

## Step 5: Update memory

After cleanup, write or update:
- `memory/project_*_board_cleanup_*.md` — what was on the board, where it went, any notable findings
- Any new `project_*.md` or `reference_*.md` entries for meaningful context extracted from tasks
- Update the relevant `INDEX_*.md` pointer

---

## Sales boards specifically

Early-stage sales boards are mostly status labels with empty descriptions. Efficient approach:
1. Filter immediately to tasks with non-empty `text_content`
2. For each non-empty task: is this a lead with actionable context? → park in memory/ideas. Is it a won/lost status with no content? → nothing to preserve.
3. The empty tasks are noise — delete without hesitation.

---

## Known incidents from first run (2026-07-20)

- A live credential was found in plaintext in task descriptions that had sat there for months. It was scrubbed before deletion and rotation was requested.
- Lesson: even seemingly innocuous tasks like "Configure SMTP email service" can contain live credentials buried in a description written months ago.
