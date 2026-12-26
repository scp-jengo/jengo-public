---
id: committed-dist-crlf-only-diff-noise-before-staging
tags: [git, build, orchestration]
domain: worktree
---
# Committed `dist/` output: a fresh build can show dozens of "modified" files that are pure CRLF noise

**Date observed:** 2026-08-22
**Concrete instance:** ClickUp 869enk23h (jengo-web) — PR #19

## The pattern

Some repos commit their compiled output (`backend/dist/*.js` alongside
`backend/src/*.ts`) rather than `.gitignore`-ing it, presumably so the repo
can be deployed straight off a checkout with no build step. Running the
project's own build (`tsc`, `vite build`) inside a worktree on this Windows
host, as part of the VERIFICATION GATE, then makes `git status --short` show
**dozens of unrelated `dist/` files as modified** — files whose source you
never touched (a `mailer.js`, an `auth.js`, a `voice.js` untouched by this
task's diff).

The cause: the originally-committed `dist/` files were built with LF line
endings; a fresh `tsc` run on this host + git's `autocrlf`/CRLF-on-touch
config re-normalizes every file `tsc` re-emits, even ones whose actual JS
content is byte-for-byte identical to before. `git status --short` still
flags them as `M` because the working-tree bytes differ from the index —
but the *content* diff is empty.

**Do not `git add -A` (or blindly stage the whole `dist/` directory) after
running a build in a worktree like this** — that stages real content changes
mixed in with dozens of pure line-ending touches, bloating the diff and
making review harder, and risks a PR whose stat block looks like it touched
half the backend when it touched four files.

## The check

Before staging any `dist/` file, verify it against `HEAD` specifically (not
the index — `git diff --stat` alone compares working tree to index, which is
useless here since nothing has been staged yet):

```bash
git diff HEAD --stat -- path/to/dist/file.js
```

Empty output (ignore the "LF will be replaced by CRLF" warning on stderr —
that's just autocrlf noting what it *would* do, not a diff) = zero real
content difference, do not stage it. Non-empty output = a genuine change,
almost certainly the compiled output of a `src/` file you actually edited.

Faster for a whole directory: `git diff HEAD --stat -- backend/dist/
frontend/dist/` once, then only stage the files that actually appear in that
output, plus the `src/` counterparts, explicitly by path:

```bash
git add backend/src/routes/api.ts backend/dist/routes/api.js ...
git commit -- backend/src/routes/api.ts backend/dist/routes/api.js ...  # never bare `git commit -m` here either
```

## Why this matters beyond tidiness

A reviewer (human or agent) sees a 40-file diff and has to determine which
of those 40 are real. That's exactly the "unreviewable diff" failure mode
zero-tolerance guidance already warns about for audit-style PRs — except
here it's self-inflicted by the build step, not the task's actual scope.
Filtering it out before staging keeps the PR's diff scoped to what actually
changed (in this case: 4 backend files + 4 frontend files + the necessarily-
regenerated `frontend/dist` bundle, whose hashed filename changes on every
build regardless of content — that one's unavoidable and fine to include).

## Reusable takeaway

Any repo with committed build output + a Windows worktree host is a
candidate for this noise. Before the final `git add`/commit in the
VERIFICATION GATE build step: run `git diff HEAD --stat -- <dist-dir>` and
use its output as the staging list, not `git status --short`'s raw
modified-file list (which conflates real and noise changes identically as
`M`).

### Cross-reference

Complements `shared-repo-append-races-concurrent-full-file-rewrite.md` and the
other staging-hygiene guidance in `jengo-integration.md` Phase 7 — those are
about *who else's* content might ride along in a shared clone; this is about
your *own* build tooling producing noise in an otherwise-normal worktree.
