---
title: A throwaway git repo used in a Windows integration test can't be deleted without clearing read-only attributes first
source: JengoWork task 4 (<github-org>/taskmanager, RepoWatch, 2026-08-12)
type: discovery
date_integrated: 2026-08-12
tags: [windows, git, dotnet, xunit, integration-test, file-attributes, csharp]
relevance_to_jengo: any C# (or other .NET) integration test that spins up a real throwaway git repo on disk on a Windows host, instead of mocking git — the standard cleanup call fails every time, not intermittently
---

# Windows git-repo integration test: `Directory.Delete(recursive: true)` fails on git's own read-only object files

## Core Claims
1. On Windows, `git` (2.54, and this is a long-standing git-for-windows behavior, not version-specific) creates files under `.git/objects/**` with the read-only file attribute set. This is git's own integrity precaution for loose objects, not something the test or its OS user did.
2. .NET's `Directory.Delete(path, recursive: true)` refuses to delete a read-only file and throws `System.UnauthorizedAccessException: Access to the path '<40-hex-char-object-name>' is denied.` — the exception message names the git *object* file, not the repo root, which can look unrelated to git at first glance if you don't recognize the 40-hex-char shape as a SHA.
3. This is 100% deterministic, not a race or a flaky-test symptom: every single test that constructs a real git repo and later disposes/deletes it fails the exact same way, the exact same line, every run.
4. The fix is two lines before the delete: clear `FileAttributes.Normal` on every file in the tree first.
   ```csharp
   foreach (var file in Directory.EnumerateFiles(Path, "*", SearchOption.AllDirectories))
       File.SetAttributes(file, FileAttributes.Normal);
   Directory.Delete(Path, recursive: true);
   ```
5. Because this typically runs in a test's `Dispose()`/teardown, the failure surfaces as a **test FAILURE**, not a harmless cleanup warning — xUnit (and most runners) treat an exception thrown from `IDisposable.Dispose()` during test teardown as a failed test, even though every assertion in the test body already passed. Reading only the top of the stack trace can misdirect debugging effort toward the test's actual logic when the real bug is purely in cleanup.

## Key Concepts
- **Loose object read-only marking**: git marks committed object files read-only on Windows (and on POSIX, via file mode `0444`) as a defense against accidental corruption of content-addressed, immutable objects. This is intentional git behavior, universal to any repo git creates, not specific to a particular test setup.
- **`Directory.Delete` vs. `git`'s own cleanup**: `git`'s own commands (`rm -rf` on POSIX, or letting git manage its own working directory) don't hit this because POSIX `rm` and most shells ignore the read-only bit for the *owning* user by default, or because `git` itself clears attributes it set when appropriate. .NET's `Directory.Delete` does not special-case this — it respects the OS-level read-only attribute unconditionally.

## Architecture / Mechanism
Observed directly on this session's `TestGitRepo` xUnit test helper (`TaskManager.Api.Tests/TestGitRepo.cs`, <github-org>/taskmanager): a helper class wraps `git init`/`git commit` (via `ProcessStartInfo` + `ArgumentList`, not a git library) to give integration tests a real throwaway repo to exercise a `git log`/`git rev-list`-shelling-out service against (RepoWatch's `GitChurnService`) — deliberately not mocked, since the whole point of the feature under test is its interaction with the real git binary.

First test run: 5 of 6 tests failed, all with the identical stack trace bottoming out in `TestGitRepo.Dispose() → Directory.Delete(..., recursive: true) → RemoveDirectoryRecursive → UnauthorizedAccessException` on a bare 40-character hex filename (a git object). The 6th test (the only one of the six that didn't construct a `TestGitRepo`) passed cleanly — confirming the failure was 100% attributable to disposal, not to any assertion in the test bodies (all of which had, in fact, already executed and passed by the time `Dispose()` ran and threw).

Fix applied and reverified: enumerate every file recursively and call `File.SetAttributes(file, FileAttributes.Normal)` before `Directory.Delete`. Full test suite went from 5 failed / 21 passed to 26/26 passed with zero other changes.

## Implications for Jengo
- Any future task that needs a real (not mocked) git repo inside a .NET test — churn analysis, hook behavior, merge-conflict simulation, whatever — will hit this exact failure on this Windows host, guaranteed, the very first time cleanup runs. Build the attribute-clearing step into the test helper from the start rather than debugging it fresh each time.
- The same class of bug can appear for ANY test fixture that shells out to a tool which marks its own output read-only on Windows (git is the confirmed case here, but the general principle — "clear attributes before recursive delete on Windows" — generalizes to other tools with similar integrity-protection conventions).
- Don't misdiagnose this as a test-logic bug: if a `Dispose()`-triggered `UnauthorizedAccessException` names a 40-hex-char file inside a `.git` folder, it is this issue, not a bug in the code under test. Check the stack trace's *originating* frame (where the exception is thrown), not just the top test method name.

## Connections to Existing Knowledge
- General "Windows git quirks on this host" theme — see other entries under `git-*`/`windows-*` prefixes for related but distinct Windows/git friction points (none of the existing ones cover object read-only attributes specifically as of this writing).

## Actionable Takeaways
- Any new `TestGitRepo`-style helper (or equivalent for another shelled-out CLI tool) on this Windows host should include the `SetAttributes(Normal)` sweep in its `Dispose()`/teardown from the first draft, not discovered via a failing test run.
- When a `Dispose()`/teardown-time exception in a Windows CI/test run names a bare hex-looking filename, check whether it's a `.git/objects/**` path before assuming the failure is in the test's own logic.
