---
title: A Contains() URL/path assertion can pass on a doubled path segment it was written to catch
source: iam-system task 869ec3dn6, PR #82 round 2, 2026-08-09
type: pattern
date_integrated: 2026-08-09
tags: [testing, url-construction, assertion-design, code-review]
relevance_to_jengo: recurring test-writing mistake when a regression test targets a "duplicated prefix" bug class
---

# Contains() assertions can pass on the exact bug they were meant to catch

## Core Claims
1. When a reviewer asks to strengthen a test so a specific bug "stays caught," `Assert.Contains(expectedSubstring, actual)` is often the wrong tool — a doubled path segment can still contain the expected substring as a second, later occurrence.
2. `Assert.StartsWith(...)` (or a full equality check) is the correct strengthening when the bug class is "an extra prefix segment got inserted."
3. Don't trust a strengthened assertion by inspection alone — reintroduce the original bug locally, confirm the test fails, then revert and confirm it passes again. This takes one extra `sed`+test-run cycle and is the only real proof the test does what it claims.

## Key Concepts
- **Substring-overlap blind spot**: `"https://x.com/auth/auth/magic-link?token=".Contains("/auth/magic-link?token=")` is `true`, because the second `/auth/` segment plus everything after it forms a valid match for the pattern. The assertion cannot distinguish "the correct single occurrence" from "a duplicated occurrence that happens to contain a valid occurrence inside it."
- This is specific to prefix-duplication bugs (`{base}/auth` + hardcoded `/auth/...` = `{base}/auth/auth/...`). It does not generalize to all `Contains` misuse — it's specifically dangerous when the very thing you're testing for is a segment that could legitimately repeat in a longer, buggy string.

## Architecture / Mechanism
Concretely, in `MagicLinkService.cs`:
```csharp
var magicLinkUrl = $"{baseUrl}/auth/magic-link?token={token}";  // BUG: baseUrl already ends in /auth in prod
```
Sibling `OtpService.cs` built the equivalent 2FA link correctly: `$"{baseUrl}/verify-2fa?..."` — no extra prefix.

Original test fixture used `BaseUrl = "https://iam.example.com"` (no `/auth` suffix), so the bug's `.../auth/magic-link` output looked identical to correct output under a `Contains("/auth/magic-link?token=")` check — the test literally could not distinguish buggy from fixed code, because the fixture never matched the production shape.

The reviewer's fix instruction had two parts, and both were necessary:
1. Change the fixture's `BaseUrl` to match production shape (`"https://iam.example.com/auth"`).
2. (Not stated explicitly, but required) — replace `Contains` with `StartsWith`, because even with the corrected fixture, `Contains` still passes on the buggy double-`/auth/` output — the pattern `/auth/magic-link?token=` is a valid substring starting at the *second* `/auth` occurrence in `.../auth/auth/magic-link?token=...`.

## Implications for Jengo
- When a code-review comment says "update the test fixture so this stays caught," treat that as an instruction to review the ENTIRE assertion, not just the fixture's input value. A fixture change alone is not sufficient if the assertion method (`Contains`) has its own blind spot.
- General rule for any test guarding against a "duplicated/extra prefix" class of bug: assert with `StartsWith` or exact string equality on the full expected URL, never `Contains` on just the suffix/pattern portion.
- Always verify a strengthened regression test empirmentally: temporarily reintroduce the bug, run the specific test, confirm RED, then revert and confirm GREEN. Do this in the same session before pushing — it's cheap (one sed + one filtered test run) and it's the only way to know the fix instruction was actually followed correctly rather than just superficially (fixture changed, assertion still weak).

## Connections to Existing Knowledge
- Sibling of `merged-pr-grep-verification-misses-wrong-test-assertions.md` (grepping production code isn't enough; a merged PR's own tests can be wrong) — this is the mirror case: a test whose assertion is too *weak* to catch what it claims to guard, discovered pre-merge via reviewer feedback rather than post-merge via a failing run.

## Actionable Takeaways
- Default to `StartsWith`/exact-match over `Contains` whenever the assertion targets a URL, path, or any string where a legitimate value could be a strict suffix of the buggy value.
- When asked to "make sure this stays caught," always do the reintroduce-bug-and-rerun check before considering the task done.
