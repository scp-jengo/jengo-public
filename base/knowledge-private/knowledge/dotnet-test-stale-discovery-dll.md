---
name: dotnet-test-stale-discovery-dll
description: dotnet test --no-build can show stale test count when new test files were added since last full build; clean rebuild required to refresh test discovery DLL
metadata:
  type: feedback
---

# dotnet test stale discovery DLL — review gotcha

**Rule:** When verifying a PR's claimed test count, run `rm -rf bin obj` + `dotnet build` before `dotnet test`. Do NOT use `--no-build` if the PR added new test files. Incremental compile picks up the new source, but the cached test DLL may still be the old one — leading to false "tests not added" findings.

**Why:** Encountered in seo-god PR #513 review (2026-05-22). Developer claimed "+26 new tests (289 total)". First run of `dotnet test --no-build` returned 263 (= old baseline). Looked like the tests weren't actually wired up. After `rm -rf backend/SEOGod.Tests/bin backend/SEOGod.Tests/obj` + clean rebuild: 26 Payload tests discovered, 289 total. The new file `PayloadIntegrationTests.cs` was implicitly globbed via the project's SDK-style `<Project Sdk="Microsoft.NET.Sdk">` — present in source the whole time, just not in the cached test discovery DLL.

The build succeeding cleanly with 0 errors is NOT proof that test discovery picked up the new file. Test discovery happens at `dotnet test` time against the built DLL, and the build was incremental so the test DLL may not have been re-emitted with the new test classes.

**How to apply:** During PR review of any .NET PR that adds new test files:
1. Default to `rm -rf <TestProject>/bin <TestProject>/obj` before running tests, OR
2. Use `dotnet test` without `--no-build` so it forces a fresh build pass

If the claimed test count doesn't match on first run, do NOT immediately treat it as a false claim — re-verify with a clean rebuild before raising it as a review blocker. Wasted reviewer cycles and developer credibility hit otherwise.

Cross-link: [[feedback_seo_god_test_patterns]] for the broader SEO God test project conventions.
