# Worker marks success on a non-raising return: warning/stub paths must raise (JengoMail PR #85, task 6156)

## What happened
Review of PR #85 (stale branch `feature/social-inbox` merged into develop, JengoMail board 37). The Python scraper `scraper/social_monitor.py` `run_send()` is:

    send_fn(page, msg)      # per-platform sender
    mark_sent(msg["id"])    # POST /api/social/{id}/sent

and `mark_sent` ran whenever `send_fn` returned without raising. But the senders signalled failure by printing:
- `send_linkedin`: message box missing, send button missing, or no `li_dm_` thread id -> `print("Warning ...")` and return.
- `send_facebook` / `send_youtube`: stubs that only `print("not yet implemented")`.

Result: every one of those approved replies was flipped to `sent` in JengoMail (UI shows "verstuurd", scraper queue empties) while nothing was posted, and nothing ever retries. A throwaway harness (fake `playwright.sync_api` module loaded via `importlib.util.spec_from_file_location`, `get_approved`/`mark_sent` monkeypatched, `time.sleep` no-op) made it concrete: original marked 4/4 unsent messages as sent, fixed version 0/4. Fix: all failure paths raise (`RuntimeError`, `NotImplementedError`); the existing `except Exception` in `run_send` prints and skips `mark_sent`, so the message stays `approved` and is retried.

## Pattern
Any "do the side effect, then record success" loop whose recorder runs on a normal return makes `print`/`log.warning`/`return` into silent success. Check every branch of the worker function for a path that ends without having done the side effect. Stubs count: a stub in a dispatch table must raise, not print. When reviewing a queue consumer, grep for the status-write call and ask what each early `return` in the handler means to it.

## Review-process lessons (same task)
- The TODO session had filed a follow-up (ownership of the Social inbox, A/B/C decision) whose own text said "must be fixed before or together with the PR #85 merge". The REVIEW session must treat that as a merge blocker: the only A/B/C proposal on it was the agent's own recommendation, no human reply, so merge was held, a `**What I need from you:**` comment posted, task moved to `feedback` (board 37 review lane rejects `needs input` with 200 + err), the owner assigned. Small defects found along the way were fixed on the PR branch (commit df28797) rather than bounced.
- JengoMail is multi-user with per-user scoping (task 3215, `OwnershipScopingTests`); a new controller with bare `[Authorize]` and `FindAsync(id)` is a privacy regression of an explicit invariant even when the data is only drafts.
- Frontend: `JSON.parse(x || '[]').length` in render, on a field stored unvalidated from an ingest endpoint, crashes on the literal `null`. Put parsing in a helper that returns `[]` for anything that is not an array (unit-testable, matches the repo's pure-`.ts` vitest pattern; no jsdom here).
- Windows: `python -c` in Git Bash does not understand `/c/...` paths, use `C:/...`. Importing a module through importlib writes `__pycache__` next to it; delete it before `git add`.

## Related
[[jengomail-6153-stale-branch-remerge-pr82-empty-fix-shipped-as-pr56-board37-review-to-feedback]], [[jengomail-3226-per-user-scoping-invalidates-global-preference-design]]
