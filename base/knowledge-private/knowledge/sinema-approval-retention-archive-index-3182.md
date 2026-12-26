---
title: File-per-record store that "only grows" and is polled: split hot/archive + append-only summary index, never delete
source: task 3182 (Sinema, JengoWork board 27)
type: pattern
date_integrated: 2026-09-14
tags: [performance, retention, audit-trail, file-storage, polling, sinema]
relevance_to_jengo: recurring shape across Jengo's own file-based project stores (Sinema's ProjectStore is one of several ad hoc JSON-per-record persistence layers in the fleet) and any polled list endpoint backed by one-file-per-record storage.
---

# File-per-record store that "only grows" and is polled: split hot/archive + append-only summary index, never delete

## Core Claims

1. A one-JSON-file-per-record store (no DB) that is polled frequently (sub-5s interval) and
   never prunes becomes its own bottleneck purely from directory enumeration + per-file
   open/read/parse cost, independent of any per-file payload size.
2. When a naive fix already cut a redundant N-times-per-request read down to once (as PR #44's
   review did here), that only removes a constant factor — it does not change the O(total
   historical record count) scaling, so the slowdown returns as the record count grows.
3. "Delete old records" is the wrong shape whenever a record is itself proof of an event (who
   decided what, when, on what terms) — an audit/expense trail. The task's own framing: "een
   besliste approval is een uitgavebewijs... dus 'na 30 dagen weggooien' is de verkeerde vorm."
4. The fix that satisfies both constraints (bounded poll cost + nothing ever deleted): split
   "hot" (still-actionable) records into a small folder that naturally self-limits in size,
   move "resolved" records into an archive folder that is never enumerated by the polled path,
   and maintain a lightweight append-only summary index (one compact JSON line per resolved
   record — enough for list/history display, not the full payload) that IS what the polled
   endpoint reads for history. The full record stays one lookup-by-id away via the archive.

## Key Concepts

- **Hot folder**: holds only records still awaiting action. Size tracks the size of the
  outstanding queue, not the system's total lifetime record count — this is what makes
  re-enumerating it on every poll safe regardless of how long the system has been running.
- **Archive folder**: full, unmodified records for everything resolved. Write-once, read-by-id
  only. Never enumerated by a polling endpoint.
- **Append-only summary index** (JSONL, one compact object per line): the answer to "list
  history without opening N archived files." Written once per resolved record, alongside the
  archive write, inside the same lock/transaction. Never rewritten/compacted — a resolved
  record's summary line is immutable, matching the "never rewritten afterwards" invariant the
  full record already had.
- **Full record still retrievable by id, unconditionally**: the get-by-id path checks hot, then
  archive, so "resolved" never means "no longer reachable" — only "no longer eagerly re-read on
  every poll."

## Architecture / Mechanism

Applied in Sinema's `ProjectStore`/`GenerationApprovalService` (backend/Sinema.Api/Services/):
- `SaveApproval(a)`: if `a.Status` is still `pending`, write/overwrite the hot-folder file as
  before. If `a.Status` is `approved`/`rejected` (terminal), write the full record to
  `approvals/archive/approval-{id}.json`, delete the hot-folder copy, and append a compact
  (non-indented — see gotcha below) summary line to `approvals/index.jsonl`.
- `GetApproval(id)`: check the hot folder first, fall back to the archive. Always returns the
  full record (including fields the summary index omits, like an array of source-material
  metadata) regardless of status.
- `ListPendingApprovals`/`ListDecidedApprovals`: the former re-reads the hot folder in full
  every call (cheap — bounded by outstanding-queue size); the latter reads the one index file
  (cheap — one file open, sequential parse, no per-record file-system syscalls).
- The service's combined `List(status)` routes by status: `pending` → hot only, terminal → index
  only (filtered), unset → concat of both, sorted the same way the old single-listing did.

**Gotcha (caught only by a failing test, not by reasoning about the design):** if the project's
JSON serializer options default to `WriteIndented = true` (pretty-printed, multi-line), naively
reusing those same options to write index lines breaks a JSONL reader that assumes one JSON
object per line — a `File.ReadLines(...).Select(JsonSerializer.Deserialize<T>)` throws
"Expected depth to be zero at the end of the JSON payload" because each "line" is actually a
half-written multi-line object. Fix: a dedicated non-indented options instance
(`new JsonSerializerOptions(existing) { WriteIndented = false }`) for the index writer only —
the archive/hot-folder writers keep using the pretty-printed default for human-readability.

## Implications for Jengo

- Before proposing "add a retention/cleanup policy" for any Jengo-adjacent or client system,
  check whether the records being cleaned are themselves evidence of a decision/expense — if so,
  the correct fix is almost always index-and-archive, not delete-after-N-days, even when the
  task's own title says "retention."
- When a polled endpoint (sub-5s interval, common in this fleet's dashboard/panel UIs) sits on
  top of one-file-per-record storage, treat "does the poll cost scale with total historical
  count or with outstanding/active count" as the diagnostic question before reaching for
  caching/memoization — a structural hot/archive split answers it more durably than an
  in-memory cache with an invalidation policy to get wrong.
- Watch for the `WriteIndented` gotcha specifically whenever converting an existing
  pretty-printed one-file-per-record convention into an append-only JSONL index in a .NET
  `System.Text.Json` codebase — it will not show up in a build, only in a test that actually
  reads the index back.

## Connections to Existing Knowledge

- Sibling of the general "tracker-status drift" and "stale ambient checkout" caution notes on
  Sinema (`sinema-board27-repo-mapping-and-phase-ticket-status-drift.md`,
  `sinema-3180-approvals-inbox-hardcoded-to-vault-single-source.md`) — same repo, same
  `GenerationApproval`/`ProjectStore` subsystem (task 3151 → PR #44 → this task, 3182).

## Actionable Takeaways

- If another Jengo-fleet project surfaces a "this folder only grows and gets fully re-read on
  every poll" complaint, reach for this exact shape (hot/archive split + append-only summary
  index) before reaching for a TTL-based delete, especially if any record in that folder is
  itself evidence of a human decision or a billable event.
