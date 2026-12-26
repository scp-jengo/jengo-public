---
title: better-sqlite3 13 on the orchestration host - `npm ci` fails on node-gyp, `npm ci --ignore-scripts` works (prebuilds ship in the package)
source: task 4000 (jengo-live-meeting worktree), 2026-09-24
type: tool
date_integrated: 2026-09-24
tags: [npm, better-sqlite3, node-gyp, windows, worktree, jengo-live-meeting]
relevance_to_jengo: any fresh worktree of a repo depending on better-sqlite3 needs node_modules before tests can run; the obvious `npm ci` fails on this host and looks like a dead end
---

# better-sqlite3 13.x: skip the install script, use the shipped prebuild

**Symptom.** `npm ci` in a fresh worktree of `jengo-live-meeting` (better-sqlite3 ^13.0.3, Node 24)
dies with `gyp ERR! find VS ... Could not find any Visual Studio installation`, leaves a half-built
`node_modules` (EPERM rmdir warnings on `openai/`), and no other worktree of the repo has a built
`better_sqlite3.node` to borrow.

**Cause.** The package has `binding.gyp` and no `install` script, so npm falls back to
`node-gyp rebuild`, which needs Visual Studio (not installed on this host). But the tarball already
contains `prebuilds/win32-x64.node` (plus darwin/linux variants) and loads it at runtime.

**Fix.** `rm -rf node_modules && npm ci --ignore-scripts`, then
`node -e "new (require('better-sqlite3'))(':memory:')"` to prove it loads (7 s, worked on Node 24.16).
The live `C:\meeting\node_modules` was installed the same way (prebuilds dir, no `build/Release`),
which is the tell: a package dir with `prebuilds/` and no `build/` means scripts were skipped.

**Caveat.** `--ignore-scripts` skips every dependency's install script; fine for this repo (only
better-sqlite3 has one that matters), check before using it on a tree with other native deps.

Related host quirk seen in the same session: `test/iam-only.test.js` fails on Windows with a libuv
`UV_HANDLE_CLOSING` assertion AFTER its 5 assertions pass; identical on pristine develop and green
on Linux CI. Judge a Windows run by whether the failure is that teardown crash, not by the red mark.

**Reconfirmed 2026-09-29 (task 4458, same repo, different worktree) — and a worse workaround was
tried first because this note wasn't found before improvising.** Hit the identical `node-gyp`/no-VS
failure in a fresh worktree; instead of grepping the knowledge base for `better-sqlite3` first, the
session copied a sibling worktree's entire `node_modules` directory over (`cp -r
../jengo-live-meeting-XXXX/node_modules .`) — this worked, but silently pulled in that sibling's
exact dependency tree, including an unrelated `package.json`/`package-lock.json` classification
drift for two unrelated packages (`@modelcontextprotocol/sdk`, `zod` moving between `dependencies`/
`devDependencies`) that a subsequent `npm install` then "fixed" back into a real, unintended
`package-lock.json` diff — caught only by reading `git status` before committing, and reverted with
`git checkout -- package-lock.json`. `npm ci --ignore-scripts` (or even just `npm install
--ignore-scripts` for a lighter reconciliation, which is all that's needed since the lockfile
itself hasn't drifted) is strictly better: no risk of pulling in a sibling worktree's unrelated
package state at all. **Reusable process lesson, not just a tooling fact:** before improvising a
workaround for an environment/tooling failure, grep `jengo-knowledge-private/knowledge` for the
failing tool/package name FIRST — the KNOWN PROJECT CONTEXT block a dispatch prompt auto-assembles
only shows a handful of the most-recent matching notes plus a "N more not shown" count, so a real,
already-documented fix for exactly this failure can exist in the knowledge base without ever
surfacing in that truncated list. See
knowledge/jengo-live-meeting-4458-improvised-workaround-when-documented-fix-existed.md for the
fuller writeup of this specific gap.
