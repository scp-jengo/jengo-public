---
title: Committed dist/ plus autocrlf produces false-positive git status noise
type: pattern
---

# Committed dist/ plus autocrlf produces false-positive git status noise

Some repos commit build output (`dist/`) as their deploy convention (check `git log -- <dist-path>`). After a fresh worktree plus a full rebuild with `core.autocrlf=true`, `git status --short` can flag 30-40 regenerated files as modified although `git diff <file>` is empty (only a "LF will be replaced by CRLF" warning).

Discipline before staging:
1. Use `git diff --stat` (not `git status`) to see which files have real content changes.
2. Stage only the source files you edited, the `dist/` files with real diffs, and any newly content-hashed frontend asset plus the now-stale one as a deletion.
3. Never `git add -A` or `git add dist/` blindly: it produces an unreviewable PR diff full of line-ending noise.

Content-hashed assets (Vite and similar) legitimately get a new filename after any source change; that part is a real change.
