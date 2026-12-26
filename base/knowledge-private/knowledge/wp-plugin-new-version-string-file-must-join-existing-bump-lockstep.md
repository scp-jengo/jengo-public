---
title: A new file carrying the plugin version must be wired into the existing bump-lockstep script immediately, not later
source: task 869efjuha (simple-translation-manager, PR #28)
type: pattern
date_integrated: 2026-08-08
tags: [wordpress, versioning, plugin-check, ci, technical-debt]
relevance_to_jengo: recurring failure mode across every repo that has a "bump version everywhere" script and later gains a new file that duplicates the version string
---

# New version-string file must join the existing bump-lockstep script immediately

## Core Claims

1. When a repo already has a script that keeps a version string in lockstep across N files
   (e.g. `bin/bump-version.php` syncing `VERSION`, `package.json`, and a plugin header), adding
   an (N+1)th file that also carries the version string — and NOT wiring it into that script in
   the same change — creates a bug that is dormant until the next release, then fires silently.
2. This is exactly how the same bug that a task was created to fix gets silently reintroduced:
   WordPress.org's readme.txt `Stable tag` must equal the plugin's `Version:` header. Fixing a
   Plugin Check `no_stable_tag`/mismatch error by hand-writing `Stable tag: 1.2.1` to match the
   *current* version does nothing to stop the *next* `major|minor|patch` bump from drifting it
   again, if the bump script doesn't know the new file exists.
3. The fix is cheap when caught immediately (a few lines in the bump script + a test case) but
   expensive when caught later (another Plugin Check failure report, another investigation to
   re-discover the same root cause).

## Key Concepts

- **Version-lockstep script**: any script whose whole purpose is "one command updates the
  version everywhere so humans don't have to remember N manual edits." Existence of such a
  script is itself the signal to check: does it know about every file that currently holds
  the version string?
- **Silent re-break**: a fix that repairs the *current* mismatched value without repairing the
  *mechanism* that will produce the next mismatch. Looks identical to "fixed" until the next
  release cycle.

## Architecture / Mechanism

In `simple-translation-manager` (WordPress plugin), `bin/bump-version.php` already updated
`VERSION`, `package.json`'s `version` field, and the plugin file's `Version:` header +
`STM_VERSION` constant in one call, with `VersionConsistencyTest.php` asserting all three agree
statically and that the bump function updates all three together. When task 869efjuha added
`readme.txt` (previously absent — that absence was the bug the task fixed), the natural mistake
would have been to hand-write `Stable tag: 1.2.1` and stop. Instead, `stm_bump_version()` was
extended to also rewrite `readme.txt`'s `Stable tag:` line (guarded with `is_file()` so repos
without a readme.txt at all still bump cleanly — same function, one optional block), and
`VersionConsistencyTest.php` gained: (a) a readme-Stable-tag assertion in the static-agreement
test, (b) a readme assertion in the bump-lockstep test, (c) a new
`test_bump_version_without_a_readme_file_still_bumps_the_rest` back-compat case.

## Implications for Jengo

When any task adds a new file that duplicates an existing version/build/config string that a
repo already has a "sync everywhere" script for, treat wiring the new file into that script as
in-scope for the SAME PR — not a follow-up. Check for the script's existence (grep for
`bump-version`, `sync-version`, `release.sh`, or similar) before finishing any task that touches
a versioned artifact. This generalizes beyond WordPress: any monorepo/package with a
`scripts/bump.*` or Makefile `bump` target is the same shape of risk.

## Connections to Existing Knowledge

- General class: "fixed the symptom, not the mechanism that reproduces it" — same family as
  the merged-PR-grep-verification-misses-wrong-test-assertions pattern (fixing what's visible
  now without covering what regenerates the bug).

## Actionable Takeaways

- Before closing any task that adds a new file carrying a duplicated version/build string,
  search the repo for an existing lockstep/bump script and wire the new file in in the same PR.
- Add a test asserting the new file's value against every other source of the same string, not
  just a manual textual match at fix-time.
