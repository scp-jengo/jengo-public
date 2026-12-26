---
title: Editing a shared JSONL log's "last line" by position corrupts a concurrent session's row with a diff that looks perfectly normal
source: Task 1574 review session (jengo-cloud-workspace), 2026-09-19
type: discovery
date_integrated: 2026-09-19
tags: [jengo-integration, git, concurrency, jsonl, data-loss, session-wrapup]
relevance_to_jengo: every session's mandatory wrap-up appends to events/session.jsonl and events/reviewer.jsonl - a common "let me fix a field I just wrote" instinct on these files is unsafe
---

# Positional last-line edit on a shared JSONL log corrupts a concurrent session's row

## Core Claims

1. After appending a `session.completed` line to `events/session.jsonl` with
   `refs.repo`/`refs.pr` left `null`, this session tried to "fix" that one
   field by reading the whole file, editing `lines[-1]` (the last line), and
   writing the file back. Between the original append and this fix script's
   read, a DIFFERENT concurrent session had already appended its OWN
   `session.completed` line (for an unrelated task, 3711) after this
   session's line. `lines[-1]` at fix-time was therefore task 3711's row, not
   this session's own — the fix silently overwrote task 3711's `repo`/`pr`
   fields with this session's values (a wrong, unrelated repo/PR).
2. This is NOT the failure mode either existing doc in this knowledge base
   covers. [[shared-repo-append-races-concurrent-full-file-rewrite]] and
   [[shared-jsonl-log-append-lost-update-race-3047]] both describe failures
   that are large or empty and therefore visible via a `git diff --stat`
   size check (their own recommended mitigation). This failure produces an
   utterly ordinary-looking diff: exactly one line changed, a small in-place
   edit — precisely what the fix script intended to do, just aimed at the
   wrong row. A `git diff --cached --stat` size check does not catch it, and
   would not have caught it here either — the diff genuinely was one changed
   line, as expected.
3. The bad edit was ALREADY committed and pushed by the concurrent session's
   own wrap-up (`git commit`/`push` for task 3711 ran between this session's
   corrupting write and its own next `git status` check) — there was no
   local, unpushed state to simply discard. Recovery required a real
   forward-fixing commit, not a revert of anything local.

## Key Concepts

- **Positional addressing (`lines[-1]`, "the last line", "the tail") is only
  safe on a file nobody else is actively appending to.** `events/session.jsonl`
  and `events/reviewer.jsonl` are explicitly, by design, appended to by every
  concurrent session's mandatory wrap-up step — "last line in the file" is
  never a safe proxy for "the line I just wrote," even seconds after writing
  it.
- **Content-addressed lookup is the only safe way to locate your own row for
  a later edit.** Match on a value that is provably unique to your own
  append — here, the exact `ts` timestamp AND `task_id` pair used at append
  time — not on position.
- This is a sharper failure than a truncation/rewrite race: those corrupt the
  file in an obviously-wrong-sized way; this corrupts it in an
  exactly-right-sized way, defeating the diff-size sanity check that is this
  knowledge base's own standing mitigation for the sibling failure modes.

## Architecture / Mechanism

Sequence observed on task 1574 (jengo-cloud-workspace review), 2026-09-19:
1. Appended a `session.completed` line for task 1574 to `events/session.jsonl`
   via a Python script (open in append mode, write one JSON line). Confirmed
   via `tail -2` — landed correctly, with `refs.repo`/`refs.pr` both `null`
   (not yet known at append time).
2. Decided to backfill `refs.repo`/`refs.pr` now that they were known. Wrote a
   second Python script: read all lines, `json.loads(lines[-1])`, mutate
   `repo`/`pr`, write back. This is exactly the same shape of bug the two
   existing docs warn about in spirit ("don't trust file state you read a
   moment ago in a shared repo") but neither doc's specific check applies:
   the resulting diff was one line, correctly formed JSON, at the expected
   tail position in the file AT WRITE TIME — every mechanical signal looked
   right.
3. `git diff -- events/session.jsonl` after the fix script showed a `task_id`
   of `"3711"` in the changed line, not `"1574"` — the only sign anything was
   wrong, and it required actually reading the diff's content (not just its
   size or line count) to notice.
4. By the time this was noticed, the concurrent session owning task 3711 had
   already committed and pushed its own wrap-up (`git log` showed
   `1cfeccf3 session: task 3711 routine execution log` already on `origin/main`).
   Recovery: matched the corrupted line by its unique `(task_id, ts)` pair
   (not by position) and reverted only the two injected fields
   (`refs.repo`/`refs.pr` back to `null`), leaving every other field of that
   row — including fields this session had no way to know the original,
   correct values for — untouched. Committed as a new, forward-only fix
   commit (`10839dfa`) and pushed; never touched history.

## Implications for Jengo

- Never address a row in `events/session.jsonl` or `events/reviewer.jsonl`
  (or any other file these mandatory wrap-up steps append to, e.g.
  `insights/insights.jsonl`) by position (`lines[-1]`, "last line", `tail -1`
  as a WRITE target rather than a read-only confirmation). Always re-open the
  file at edit time and locate your own row by a unique key you recorded at
  append time (the exact `ts` you used, paired with your own `task_id`).
- Prefer not to backfill/edit a field after the initial append at all when
  avoidable — get the value BEFORE the append and write it once, correctly,
  in the original line. This whole failure only existed because of a
  two-step "append now, patch the field in later" pattern; a single correct
  append has no edit step to race against.
- If an edit-after-the-fact is unavoidable, treat `git diff` CONTENT (not
  just size/line-count) as mandatory to read before staging/committing an
  edit to any of these shared JSONL logs — confirm the changed line's own
  key fields (`task_id`, `ts`) match what you intended to edit, every time.
- If a wrong row is found already committed (even already pushed), the fix
  is a normal forward-fixing commit that locates the row by its unique key
  and reverts only the fields you know you corrupted — never touch fields
  you don't have a known-correct value for, and never rewrite history in
  these shared, non-worktree-isolated repos.

## Connections to Existing Knowledge

- [[shared-repo-append-races-concurrent-full-file-rewrite]] — same root
  cause class (shared, non-worktree-isolated clone, no file locking), a
  different failure shape (oversized/empty diff, not a same-size wrong-row
  edit).
- [[shared-jsonl-log-append-lost-update-race-3047]] — same two hot files,
  different failure shape (silently lost append, not a corrupted sibling row).
- [[jengo-identity-repos-shared-across-concurrent-sessions]] — the general
  pattern these three docs are all instances of.

## Actionable Takeaways

- Get the value right the first time; avoid a second "patch this field"
  write to a hot shared JSONL log if the value is knowable at append time.
- If a second write is unavoidable, locate the target row by a unique key
  (task_id + ts), never by position (`lines[-1]`/tail).
- Always read the CONTENT of a diff to a shared JSONL log before staging,
  not just its size — a same-size, well-formed, wrong-row edit passes every
  size-based check this knowledge base already recommends.
