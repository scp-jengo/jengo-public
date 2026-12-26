# TaskManager 6004: a "garbled" message quoted from a meeting may be speech-to-text noise; trace it to the real string

Date: 2026-10-20. Board 3 (Jengo Work), task 6004, prioritize backlog score pass (V5 / E3 / U3 / IC72, landed in schedule backlog, no hold).

## What happened

The ticket said the re-quotation approval message was "broken/truncated" and quoted it from the owner's A8NAKO meeting speech:
"the quote of 100 euros is now still. Effort changed since it was quoted. The still quote is not reduced in the. Tax cannot enter planned on it."

Reading the code showed the real string is complete English: `QuoteValidity.StaleNotice` (TaskManager.Api/Services/QuoteValidity.cs), posted as a system comment by `AppDbContext.NoteStaleQuotes` when an edit makes a valid quote stale:
"[QUOTATION] The quote of 100 EUR (v1) is now stale: effort changed (5 -> 3) since it was quoted. A stale quote is not reused and the task cannot enter planned on it. Send the task back to 'quotation backlog' ... or re-confirm the existing one (POST /api/items/N/quote/confirm)."
The garbling ("still", "not reduced in the", "Tax") is the transcript. The real defect is developer wording (API path, lane names) shown to a non-programmer, not truncation.

## Why it looked like an approval request out of nowhere

Needs-human-attention cards read their callout text from the task's NEWEST comment (HumanViewController, `latestComments`). `[QUOTATION]` and `[HUMAN-INPUT]` notes are system comments (UserId null) and become the newest comment, so they replace the agent's real ask. Same mechanism as 5999. The `quote` card kind ignores comments (fixed text "Quoted: EUR x. Approve the quote ..."), and the attention view has no stale-quote awareness at all, so Approve on a stale quote fails at the has_quoted_cost gate with "Quote is stale (...)" and no explanation.

## How the live task was found (reusable)

Grep recent task comments for a distinctive phrase from the meeting: list board 3 (`GET /api/v2/list/3/task?include_closed=true&page=0..6`, read with `encoding='utf-8'`), keep tasks with `date_updated` in the last day, GET each `/task/{id}/comment`, search for "is now stale". It hit task 5670, whose title the owner also read aloud in the same passage ("a human moving a task forward must accept its below-threshold scores"). The title read aloud right before the quoted message is the pointer to the task.

## Rules of thumb

- A meeting-sourced "message is garbled" ticket: find the string in code first; if the code string is whole, the fix is wording and placement, not truncation.
- Python on this host defaults to cp1252: open JSON dumps of this board with `encoding='utf-8'` (two pages failed with a charmap error).
- Two actions exist for a stale quote: re-quote (back to quotation backlog, new price) and keep the existing quote (`POST /api/items/{id}/quote/confirm`). the owner's "let's just confirm, so it does another quotation" conflates them; a refinement should name both buttons clearly.

Related: taskmanager-5999 (system note displaces the question on the attention card), feedback-meeting-sourced-ticket-read-transcript-before-scoring.
