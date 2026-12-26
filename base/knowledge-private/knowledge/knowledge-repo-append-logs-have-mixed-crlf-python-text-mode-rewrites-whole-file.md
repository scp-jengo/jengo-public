---
title: Appending to the knowledge repo's jsonl/log files from Python text mode rewrites every line ending (mixed CRLF/LF files)
source: JengoWork task 5246 wrap-up, 2026-10-14
type: pattern
date_integrated: 2026-10-14
tags: [knowledge-repo, wrap-up, crlf, jsonl, python, scratch-clone]
relevance_to_jengo: The mandatory wrap-up appends to events/*.jsonl, insights/insights.jsonl and logs/reflection.log.md; a Python text-mode read + write silently converts the whole file and pushes a 7,000-line diff.
---

# The trap

`events/session.jsonl`, `events/clickhub-coder.jsonl`, `insights/insights.jsonl` and `logs/reflection.log.md` are MIXED line-ending files: thousands of CRLF lines (older Windows appends) with the most recent lines LF only (session.jsonl: 3821 CRLF of 3823 lines). A helper that does `open(f).read()` then `open(f,'w',newline='').write(text + line)` normalises every CRLF to LF. `git diff --stat` then shows 5,000 to 7,600 changed lines per file for a one-line append (first push of task 5246's wrap-up, 6 files, +7105/-7092) and buries other sessions' blame history.

# What to do

- Append in binary: `open(f,'ab').write(line.encode() + b'\n')` (LF is what the newest lines use), or use shell `printf '%s\n' '<json>' >> file`.
- Before committing run `git diff --stat`; a one-line append must show `1 +`. Anything bigger is a line-ending rewrite - reset and redo from the original bytes (`git show HEAD:<f>` + your tail).
- Fixing a bad push of your OWN just-made commit: `git reset --soft HEAD~1`, rebuild the files from `git show HEAD:<f>` bytes plus your tail, recommit, then `git push --force-with-lease=main:<your bad sha> origin HEAD:main` (the lease makes it fail instead of clobbering if anyone pushed meanwhile). Never plain `--force`.

# Related

The local `<jengo-root>\jengo-knowledge-private` clone is far diverged from origin (ahead/behind in the hundreds), so wrap-up pushes go through a shallow scratch clone of `user@example.com<github-org>:<github-org>/jengo-knowledge-private.git`; session counter there is a no-newline integer (read, +1, write without newline). See [[committed-dist-crlf-only-diff-noise-before-staging]] for the same noise class in a tracked build output, and [[taskmanager-5246-link-preview-og-middleware-before-auth-publicid-only-pr315-and-refinement-hold-dead-end-again]].

- Recurrence 2026-10-17 (task 5684 reviewer session): same trap again - a Python read/write in text mode over events/*.jsonl + reflection.log.md stripped the CR from 18+4+5 older lines (pushed as 6194f64be, fixed in 2876b67d3). Tell: `git show --stat` after commit shows deletions on an append-only file. Always append with `open(f, "ab")` or `printf >>`, and check `git diff --numstat` is N/0 BEFORE pushing.
