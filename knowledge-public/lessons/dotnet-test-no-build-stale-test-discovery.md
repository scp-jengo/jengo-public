---
title: dotnet test --no-build can show a stale test count after new test files were added
type: review gotcha
tags: [dotnet, testing, review]
---

# Stale test discovery with `--no-build`

When verifying a PR's claimed test count, do not use `dotnet test --no-build` if the PR added new test files. Delete the test project's `bin` and `obj` folders and build fresh, or run `dotnet test` without `--no-build`.

A PR claimed "+26 new tests (289 total)". The first `--no-build` run reported 263 (the old baseline), which looked like the tests were never wired up. After a clean rebuild, all 26 were discovered. The new file was globbed by the SDK-style project the whole time, but the cached test assembly predated it. A clean build with zero errors is not proof that discovery picked the file up.

If the claimed count does not match on the first run, re-verify with a clean rebuild before raising a review blocker. Otherwise you waste cycles and credibility.
