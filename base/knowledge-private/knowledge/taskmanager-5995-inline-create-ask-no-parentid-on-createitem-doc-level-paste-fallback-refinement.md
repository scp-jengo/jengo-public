# TaskManager 5995: refining an "inline create with picture paste" ask - check the create contract and the paste owner first

**Date:** 2026-10-20 | **Task:** JengoWork 5995 (board 3, "subtask form in task detail view is poor quality") | **Dispatch:** refinement handler, third pass on this ticket

## What was found (all on origin/develop 28aa8a2a, read-only)

1. `POST /api/items` (`CreateItem` in `WorkItemsController.cs`) has NO parent field. A sub-task is linked afterwards with `PUT /api/items/{id}/parent` (`HierarchyController.SetParent`, blocked for scoped API keys). An inline "Add sub-task" form is therefore either two calls (create, then link; a failed second call leaves an orphan task) or a small backend change (optional `ParentId` on `CreateItem`). The earlier scoring comment said "frontend only" and was wrong for the atomic route.
2. A picture cannot be uploaded before its task exists, so a "paste a picture" field inside a create form must queue the file and upload it as an attachment of the NEW task after the create call returns.
3. `TaskDetailPanel.tsx` registers a DOCUMENT-level paste listener (task 2972) that attaches any pasted image to the OPEN task. `MarkdownEditor.onImagePaste` stops that by calling `stopPropagation()`. Any new input inside the panel that accepts pictures must do the same or the image lands on the parent. This is a plausible root cause of "the text/picture field does not work well".
4. "Extra sub-tasks that show nothing / duplicates" was checked against data: `GET /api/v2/list/3/task?page=N&include_closed=true&subtasks=true` (paginate until empty, field `parent_id`) showed 28 parented tasks of 605, none with a duplicate title. So the remark describes the loading-block UI bug (separate ticket), not duplicate records.

## Handler-session mechanics confirmed again

- The prompt's `Run: run-...` id is the agent run id, not the handler correlation id. `POST /api/items/{id}/handler-outcome` answers 404 `no handler run on this task has that correlation id; a retry issues a new one` and records nothing. The comment is the outcome record.
- A description-only PUT (no value/effort/intent) kept the status at `refinement backlog` and left all scores untouched; verified by a fresh GET.
- Do not write scores in a handler run; put a re-score recommendation in the comment instead (effort went 5 -> about 8 on these findings).

## Reuse

Before specifying any "create X from inside panel Y" feature, read the create request record for the relation field and grep the host panel for document-level listeners (`document.addEventListener('paste'|'keydown'|'drop')`). Both gaps were visible in under ten minutes of reading and invisible in the ticket text.

Trap: printing a non-cp1252 character (here an arrow in a task title) from a Windows `python -` script raises `UnicodeEncodeError` and aborts the loop; set `PYTHONIOENCODING=utf-8` or encode titles to ASCII first.
