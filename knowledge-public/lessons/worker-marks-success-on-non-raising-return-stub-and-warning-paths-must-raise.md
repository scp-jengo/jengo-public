---
title: A worker that marks success on any normal return needs failure paths that raise
type: pattern
tags: [queues, workers, error-handling, review]
---

# Warning and stub paths must raise, or the worker records success

## What happened

A scraper's `run_send()` did:

```python
send_fn(page, msg)        # per-platform sender
mark_sent(msg["id"])      # record success
```

`mark_sent` ran whenever `send_fn` returned without raising. But the senders signalled failure by printing a warning and returning (message box missing, send button missing, no thread id), and two senders were stubs that only printed "not yet implemented". Every such approved reply was flipped to `sent` (the UI showed "sent", the queue emptied) while nothing was posted, and nothing ever retried. A throwaway harness with a faked browser module and monkeypatched `get_approved`/`mark_sent` showed the original marking 4 of 4 unsent messages as sent, the fixed version 0 of 4. The fix: every failure path raises (`RuntimeError`, `NotImplementedError`); the existing `except Exception` prints and skips `mark_sent`, so the message stays approved and is retried.

## Pattern

In any "do the side effect, then record success" loop, if the recorder runs on a normal return, then `print`, `log.warning` and a bare `return` become silent success. Check every branch for a path that ends without having done the side effect. A stub in a dispatch table must raise, not print. When reviewing a queue consumer, find the status-write call and ask what each early `return` means to it.

## Review-process lessons from the same review

- If the author's own follow-up ticket says a defect "must be fixed before or together with the merge", treat it as a merge blocker. Hold the merge and ask the owner when the only proposal is the agent's own recommendation.
- A new controller with bare `[Authorize]` and `FindAsync(id)` in a per-user-scoped multi-user app is a privacy regression of an explicit invariant, even when the data is only drafts.
- `JSON.parse(x || '[]').length` in a render path crashes on a stored literal `null`. Parse in a helper that returns `[]` for anything that is not an array.
- On Windows, `python -c` in Git Bash does not understand `/c/...` paths (use `C:/...`), and importing a module through importlib leaves `__pycache__` next to it: remove it before `git add`.
