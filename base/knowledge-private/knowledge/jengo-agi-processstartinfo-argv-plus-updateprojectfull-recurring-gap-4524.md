---
title: jengo-agi git ArgumentList injection fix proven live + UpdateProjectFull recurring "named but skipped" gap
source: task 4524, PR #239 (review round 1), <github-org>/jengo-agi
type: discovery
date_integrated: 2026-09-30
tags: [jengo-agi, review-checklist, command-injection, windows-processstartinfo, project-configuration, verification-technique]
relevance_to_jengo: distinguishes ProcessStartInfo direct-exec argv injection (any target .exe, not just cmd.exe) from the existing cmd.exe-subshell injection check, gives a reusable live before/after verification technique for "we fixed argument injection" PR claims, and flags ProjectConfigurationService.UpdateProjectFull as a second-time recurring hotspot where a task's own named target method gets a partial fix.
---

# jengo-agi ProcessStartInfo argv injection + UpdateProjectFull recurring gap (task 4524)

## Core Claims

1. `RepoCheckoutService.RunGitAsync` built its git invocation as `new ProcessStartInfo("git", args)` with `args` a manually-quoted interpolated string (`$"clone \"{cloneUrl}\" \"{target}\""`). On Windows, this constructor re-serializes to one command-line string that the TARGET PROCESS (git.exe) itself re-parses into argv via the standard MSVCRT/CommandLineToArgvW convention — this is a distinct vulnerability class from the WINDOWS-CMDEXE-ARGV-INJECTION-VIA-CALLER-CONTROLLED-TEXT check already in the review protocol (that one is specifically about spawning `cmd.exe` or a `.bat`/`.cmd` shim). Here there is no shell involved at all — git.exe's own C-runtime argv parser is the thing being confused, so ANY spawned executable that parses its own command line this way is vulnerable when the caller manually concatenates+quotes instead of using `ProcessStartInfo.ArgumentList`.
2. Proved live with a throwaway console harness (not just read the diff) reproducing the task's own example payload (`https://github.com/foo/bar" -c core.fsmonitor=calc "`):
   - OLD (string-concat) code: the one interpolated string splits into **6** separate argv elements once git re-parses it; `-c core.fsmonitor=calc` lands as a real, git-recognized `--config` clone option (confirmed via git's own usage text listing `-c, --[no-]config <key=value>`) — genuine option injection, this specific example additionally erred with "Too many arguments" only because of the exact trailing-quote/target positioning, not because the injection failed.
   - NEW (`ArgumentList`) code: git receives exactly **3** argv elements; the entire malicious string is passed through as one literal (malformed) URL — `fatal: unable to access '...': URL rejected: Malformed input to a URL function`. No option injection possible.
   - A normal public GitHub URL (`https://github.com/octocat/Hello-World`) still clones successfully (exit 0) through the same `ArgumentList` path — proves the fix doesn't break the legitimate case.
   - **Reusable technique**: build a tiny scratch `dotnet new console` harness (outside any repo, in `C:\temp`) that spawns the real target executable both ways side by side and diffs argv-count/behavior. Far more convincing than reading the diff and trusting "ArgumentList is used" — it directly demonstrates the before/after security property with the task's own example payload, and costs about 2 minutes.
3. Despite this, the task's Done-when explicitly had a SECOND independent bullet: `PUT /api/projects/{listId} rejects a GitHubRepoUrl that isn't https://github.com/<owner>/<repo>`. This was not implemented at all. The PR added a private `IsAllowedGitHubUrl` regex, but it is only ever consulted inside `RepoCheckoutService.EnsureCheckoutAsync` right before a clone — never at save time. `Program.cs`'s `MapPut("/api/projects/{listId}", ...)` calls `ProjectConfigurationService.UpdateProjectFull` directly with zero validation, and `UpdateProjectFull` (line ~305) does `project.GitHubRepoUrl = updated.GitHubRepoUrl;` unconditionally. Any string saves with 200 OK; the task's own "How to test" manual step ("PUT a malformed URL, confirm 400") would fail as written.
4. **`ProjectConfigurationService.UpdateProjectFull` is now a confirmed-twice hotspot** for "the task's own technical notes name this exact method/line, and the PR's fix lands everywhere else but here": task 1144 (see `jengo-agi-updateprojectfull-whitelist-drops-new-fields-1144.md`) found it silently drops newly-added `MonitoredProject` fields because it's a hand-copied whitelist, not a generic deserialize-replace; task 4524 (this doc) found it also never validates the one field (`GitHubRepoUrl`) a task explicitly asked it to validate. Same method, two independent tasks, two independent "the PUT handler looks like it does more than it does" gaps.
5. **Stale "no test project" boilerplate**: the task's technical notes said "No test project exists — use a throwaway console harness calling the real method," matching a real historical fact but no longer true — `tools/JengoAGI.Tests` is a real xUnit project (50+ test files as of 2026-09-30) that has existed since at least task 1094 and is wired into `SelfDeployService.RunUnitTestsAsync`'s pre-deploy gate. A future jengo-agi task/PR citing "no test project exists" should be treated as a claim to verify (grep `tools/JengoAGI.Tests`), not inherited — the codebase has moved on since whatever template/boilerplate produced that line.

## Key Concepts

- **Direct-exec argv reparsing vs. shell reinterpretation**: two different Windows command-injection mechanisms that both look like "the fix should use ArgumentList." `ProcessStartInfo(string program, string arguments)` on Windows builds ONE command-line string; if `program` is a normal executable (git.exe, any C-runtime-parsed binary), THAT PROCESS's own argv parser is what gets confused — no shell metacharacters (`&`, `|`, `^`) are needed, just an unescaped quote inside one argument. This is milder-looking than the cmd.exe case (no arbitrary sibling command execution) but still full argument/option injection into whatever the target program does with its own flags.
- **Live before/after harness > diff reading** for any "argument injection is now fixed" claim — the actual security property (does the malicious string count as 1 argv element or split into several) is empirically checkable in under 2 minutes and is far more convincing than trusting that `ArgumentList` appears in the diff.

## Key Relations

- Same failure shape as `SHARED-SNAPSHOT-REUSE-FOR-NEW-PURPOSE CHECK` / `DOD-ASSERTS-PRE-EXISTING-PROTECTION CHECK` in the review protocol (a task names a specific requirement against a specific method; the PR satisfies the flashier/harder half and skips the boring/easy half) — but narrowed here to a single, now twice-confirmed jengo-agi method.

## Implications for Jengo

- Any future jengo-agi task touching `ProjectConfigurationService.UpdateProjectFull` — for a new field OR a new validation rule — should be reviewed by grepping that method's body directly for the new field/check, not by trusting that `Program.cs`'s PUT handler "deserializes generically so it's covered."
- Any future jengo-agi task claiming "no test project exists" in its technical notes should be treated as possibly-stale; check `tools/JengoAGI.Tests` first.
- The Windows argv-injection live-harness technique (build a scratch console app, spawn the real target binary both ways, diff argv count/behavior) generalizes to any Windows `ProcessStartInfo` command-injection review, not just git.

## Connections to Existing Knowledge

- Direct sibling/extension of `jengo-agi-updateprojectfull-whitelist-drops-new-fields-1144.md` (same method, second independent gap).
- Adjacent to but distinct from the review protocol's `WINDOWS-CMDEXE-ARGV-INJECTION-VIA-CALLER-CONTROLLED-TEXT CHECK` (that one is cmd.exe/.bat-specific; this is direct-exec argv reparsing with no shell involved).

## Actionable Takeaways

- Task 4524 sent back to `todo` (review_confidence 30) with the exact fix direction: reuse `IsAllowedGitHubUrl` (made internal/shared) inside `UpdateProjectFull` or the PUT handler, returning 400 for a non-empty `GitHubRepoUrl` that doesn't match `https://github.com/<owner>/<repo>`; empty/null must stay allowed.
- Next reviewer/implementer touching `UpdateProjectFull`: check it first, not last — it has now independently dropped a new field (1144) and skipped a new validation rule (4524).

## Update 2026-09-30 — gap closed, PR #239 commit 441357c (same-day TODO-dispatch session)

Fixed exactly per the "Actionable Takeaways" direction above: `IsAllowedGitHubUrl` made `public static` on `RepoCheckoutService`, called from `Program.cs`'s `PUT /api/projects/{listId}` handler before `UpdateProjectFull` runs (400 for a non-empty malformed `GitHubRepoUrl`, empty/null still allowed) — validation lives in the endpoint, not inside `UpdateProjectFull` itself, since the endpoint is the single call site and the earlier bail-out avoids any partial-mutation risk.

**A permanent alternative to the scratch-console-harness technique (point 2 above), now that `tools/JengoAGI.Tests` genuinely exists (confirmed per point 5 above):** rather than a throwaway `dotnet new console` app outside any repo, make the target `private` method `internal` (one-line change) and add it to `JengoAGI.csproj`'s existing `InternalsVisibleTo("JengoAGI.Tests")` list (already present — no project-file change needed, just use it). A real xUnit test then constructs the owning service directly (`NullLogger<T>.Instance` + in-memory `IConfiguration` + the `ProjectConfigurationService` test-seam ctor from task 4091) and calls `RunGitAsync` with the exact adversarial payload — asserting both the method's return value AND the absence of a `.git` directory at the target path (proof git never got far enough to think it had a usable, possibly-injected, URL). This is strictly better than the scratch-harness for anything permanent: it ships in the PR, runs in every future `dotnet test`/pre-deploy gate, and never needs re-deriving by a later session — reserve the throwaway-harness technique for one-off manual verification during a REVIEW pass where nothing should be committed.

Verified: build clean, 868/868 tests pass (18 new in `RepoCheckoutServiceUrlValidationTests`, including a live `RunGitAsync` call reproducing the exact "URL rejected: Malformed input to a URL function" signature this doc's point 2 already documented). PR #239 updated and moved back to `review` (implementation_confidence 88).
