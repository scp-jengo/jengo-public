---
title: Committed build output (dist/) can show dozens of modified files that are pure line-ending noise
type: pattern
tags: [git, build, windows, review]
---

# Committed `dist/`: a fresh build shows CRLF-only "modifications"

## Pattern

Some repos commit compiled output (`dist/*.js` next to `src/*.ts`). Running the project's build in a worktree on Windows then makes `git status --short` list dozens of untouched `dist/` files as modified. The files were committed with LF, the rebuild plus `autocrlf` touches every re-emitted file, and the working-tree bytes differ from the index although the content diff is empty.

Do not `git add -A` or stage the whole `dist/` directory: real changes get mixed with line-ending noise and the PR looks like it touched half the backend.

## Check

`git diff --stat` compares against the index, which is useless before staging. Compare against HEAD:

```bash
git diff HEAD --stat -- path/to/dist/
```

Empty output for a file (ignore the "LF will be replaced by CRLF" warning) means no real change: do not stage it. Use that output as the staging list, plus the matching `src/` files, and stage by explicit path. A hashed frontend bundle filename changes on every build and is unavoidable.

## Why it matters

A 40-file diff forces a reviewer to find the 4 real changes. Filtering noise before staging keeps the PR scoped.
