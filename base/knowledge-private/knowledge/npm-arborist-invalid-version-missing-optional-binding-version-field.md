---
title: npm arborist crashes with "Invalid Version:" on a lockfile entry missing its version field
source: a client Insights task 869ecnnyb, 2026-08-03
type: pattern
date_integrated: 2026-08-03
tags: [npm, arborist, lockfile, rolldown, vite, windows, corrupted-lockfile]
relevance_to_jengo: a full `npm install`/`npm ci` can hard-crash on a lockfile defect that has nothing to do with the change being made, blocking every future install attempt on that repo until worked around
---

# npm arborist crashes with "Invalid Version:" on a lockfile entry missing its version field

## Core Claims

1. `npm install` (any form — full install, single-package add, even `--no-save`) can throw `TypeError: Invalid Version: ` from deep inside `@npmcli/arborist`'s dedupe logic (`node.canDedupe` → `semver.compare` → `semver.eq`) when `package-lock.json` contains a `packages` entry for an optional platform-specific binding that has `"optional": true` but no `"version"` field at all.
2. This is unrelated to whatever change triggered the install — it is a standing defect in the lockfile itself, most likely produced by a prior `npm install` run on a platform/npm-version combination that resolved the dependency graph differently and wrote an incomplete entry for a binding that never got installed locally (e.g. `@rolldown/binding-android-arm64` on a Windows-only dev box, which will never need that binary).
3. Because `semver.compare()` throws (not returns a comparable/undefined), the crash happens during tree-building itself, before npm gets to actually install anything — so it blocks not just the package that triggered the run, but *every* future `npm install`/`npm ci` in that checkout until fixed.
4. The workaround that unblocks a specific missing package WITHOUT regenerating or otherwise touching the corrupted lockfile: `npm install <pkg>@<version> --no-package-lock --no-save`. `--no-package-lock` skips writing (and more importantly, skips the arborist codepath that chokes on) the existing lockfile's version-comparison logic for the broken entry; `--no-save` avoids leaving `package.json`/`package-lock.json` in a half-updated state.

## Key Concepts

- **Optional platform bindings**: rolldown/esbuild/etc. ship one native binary package per OS+arch combination (`@rolldown/binding-win32-x64-msvc`, `@rolldown/binding-android-arm64`, ...), each marked `optional: true` in the lockfile so npm only actually resolves and downloads the one matching the current host.
- **Dedupe compare crash**: when arborist is deciding whether it can reuse/dedupe a node already in the ideal tree against a newly-placed one of the same name, it calls `semver.eq(a, b)` → `semver.compare(a, b)` → `new SemVer(a)`. If either side's stored version is `undefined` (missing from the lockfile JSON), `new SemVer(undefined)` throws `Invalid Version: ` with no further context — no file path, no package name in the error itself (only visible in the verbose log's `silly placeDep` trace immediately before the crash).

## Architecture / Mechanism

Confirmed trace (from `npm install --loglevel silly` log, task 869ecnnyb):
```
silly placeDep ROOT @rolldown/user@example.com OK for: user@example.com want: 1.2.2
verbose stack TypeError: Invalid Version:
verbose stack     at new SemVer (...semver/classes/semver.js:40:13)
verbose stack     at compare (...semver/functions/compare.js:5:32)
verbose stack     at Object.eq (...semver/functions/eq.js:4:29)
verbose stack     at Node.canDedupe (...@npmcli/arborist/lib/node.js:1137:32)
```
The lockfile entry that caused it:
```json
"node_modules/rolldown/node_modules/@rolldown/binding-android-arm64": {"optional": true}
```
— no `"version"` key at all, unlike sibling entries for the platform that actually gets installed (which do carry a version). The `packages` object in `package-lock.json` is architected so every referenced node needs a version for arborist's tree math to work; an entry missing it is a malformed lockfile, but npm's own writers can apparently produce this (seen already-present at `git show HEAD:package-lock.json`, unmodified by any recent commit) rather than only appearing from manual editing.

## Implications for Jengo

Before concluding "the environment is broken, escalate to the owner" or attempting a full lockfile regeneration (`rm -rf node_modules package-lock.json && npm install`, which risks the cross-platform divergence documented in [[npm-lockfile-cross-platform-divergence]]), check whether the crash is this specific narrow defect: `npm install --loglevel silly 2>&1 | tail -60` and look for a `TypeError: Invalid Version:` immediately after a `silly placeDep` line naming an optional platform binding. If so, the fix does not require touching the lockfile — just install the specific package(s) actually needed with `--no-package-lock --no-save`, confirm `git status --short` shows no lockfile/package.json diff, and move on. This is a much cheaper and safer fix than a full lockfile regen, which would risk introducing the Windows-vs-Linux CI divergence problem for no reason (this defect is orthogonal to what the agent is trying to accomplish).

## Connections to Existing Knowledge

- [[npm-lockfile-cross-platform-divergence]] — a different npm/optional-binding lockfile problem (missing transitive deps causing Linux CI `EUSAGE`); this doc's defect is a hard crash during dependency resolution itself, not a post-install consistency mismatch, and the fix (targeted `--no-package-lock` install) is much narrower than that doc's surgical-patch approach.
- [[unreviewed-pr-drifted-into-merge-conflict-watchdog-should-fix]] — the watchdog session (task 869ecnnyb) where this was first hit, while re-verifying a merged branch's frontend build after resolving an unrelated git conflict.

## Actionable Takeaways

1. See `TypeError: Invalid Version:` from an npm install → don't assume it's caused by your own change. Re-run with `--loglevel silly`, find the `silly placeDep` line immediately before the crash, and check that package's `package-lock.json` entry for a missing `"version"` field.
2. Fix: `npm install <exact-missing-pkg>@<version> --no-package-lock --no-save` (the package/version actually needed — read it off the `Rolldown failed to resolve import "X"` or equivalent build error, not the crashing optional binding itself, which you don't need to touch).
3. Verify no lockfile/package.json drift: `git status --short package.json package-lock.json` should be empty after the workaround.
4. Do not attempt a full lockfile regen as the first move — it fixes this defect but risks introducing the unrelated cross-platform divergence problem instead.
