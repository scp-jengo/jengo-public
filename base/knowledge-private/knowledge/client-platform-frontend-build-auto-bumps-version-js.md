---
title: a client-platform frontend `npm run build` always dirties `src/version.js`
source: task 869efxd66 (Scope /chat conversation history to the logged-in user)
type: pattern
date_integrated: 2026-08-09
tags: [a client-platform, frontend, build, git-hygiene, verification]
relevance_to_jengo: recurring VERIFICATION GATE step (npm run build) on this repo always
  produces an unrelated diff that must not be committed
---

# a client-platform frontend build regenerates `version.js` every time

## Core Claim

Running `npm run build` in `backend/frontend` on `a client-platform` ALWAYS modifies
`backend/frontend/src/version.js`, even when the PR's actual code change touches nothing
version-related. This is a `prebuild` npm script (`scripts/generate-version.cjs`), not an
optional step — it runs unconditionally before every build.

## Mechanism

`generate-version.cjs` reads the repo-root `VERSION` file and writes the current wall-clock
timestamp into `src/version.js`:

```js
const version   = fs.readFileSync(versionFile, 'utf8').trim();   // repo-root VERSION file
const buildDate = new Date().toISOString().replace(/\.\d{3}Z$/, 'Z');  // NOW, every time
fs.writeFileSync(outputFile, `export const VERSION = '${version}';\nexport const BUILD_DATE = '${buildDate}';\n`);
```

`BUILD_DATE` is always "now" — a full round-trip diff (`git diff`) shows both fields changing
even if `VERSION` itself is unchanged, because the old committed `version.js` has a stale
timestamp from whenever it was last built.

## Implications for Jengo

Any task that runs the VERIFICATION GATE's mandatory `npm run build` on this repo will see
`backend/frontend/src/version.js` show up as modified in `git status` afterward — this is
NOT part of the task's own diff and must not be staged/committed. `dist/` output is
gitignored (safe), but `version.js` is a tracked source file.

## Actionable Takeaways

- After `npm run build` (or any step that triggers the `prebuild` hook) and before
  `git add`/`git commit`, always run `git checkout -- backend/frontend/src/version.js` to
  discard the auto-bumped timestamp.
- If `version.js` shows a `VERSION` NUMBER change (not just `BUILD_DATE`), that means the
  repo-root `VERSION` file itself differs between your branch point and current `develop` —
  worth noting in the PR if it's unexpected, but still revert `version.js` itself; the
  authoritative `VERSION` file bump belongs to whatever release process owns it, not an
  unrelated feature PR.
- This is a `git checkout -- <path>` on a SPECIFIC tracked file inside a per-task worktree —
  safe (see the general worktree-only destructive-command caution in
  `jengo-integration.md` Phase 7, which is about *shared* meta-repos, not per-task worktrees).

## Connections to Existing Knowledge

- General shared-repo destructive-command caution: `jengo-system-private/skills/jengo-integration.md`
  Phase 7 (a different scope — that's about shared clones, this is a per-task worktree side
  effect).
