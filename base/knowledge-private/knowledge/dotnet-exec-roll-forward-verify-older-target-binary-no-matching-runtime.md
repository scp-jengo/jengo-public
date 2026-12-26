---
title: dotnet exec --roll-forward Major to verify an older-target-framework test binary when only newer SDKs are installed
source: task 869ecw8dq (whatsappbridge PR #38 review, 2026-08-03)
type: pattern
date_integrated: 2026-08-03
tags: [dotnet, verification-gate, ci, review-protocol, whatsappbridge]
relevance_to_jengo: the review protocol's VERIFICATION GATE requires an actual test run with pass counts before a task can move to review/testing — a misleading runtime error here can look like "tests can't be verified" when they actually can
---

# dotnet exec --roll-forward Major to verify an older-target binary

## Core Claims
1. `dotnet path/to/App.dll` fails with "You must install or update .NET to run this application" when the app targets an older major runtime (e.g. `net8.0`) than every SDK/runtime installed on the machine (e.g. only `9.0.16`/`10.0.8` present) — this is a hard runtime-resolution failure, not a build failure.
2. The fix is `dotnet exec --roll-forward Major path/to/App.dll [args]`, which explicitly permits the host to roll the requested framework version forward across major versions to satisfy the run.
3. This does NOT require reinstalling any SDK, editing the `.csproj`, or adding a `runtimeconfig.json` override — it's a single CLI flag on the invocation.
4. The build itself (`dotnet build App.csproj`) succeeds fine in this scenario — only running the produced DLL directly fails. This can trick a reviewer into concluding "build clean, but I can't verify the runtime behavior/tests" and understating what was actually verifiable.

## Key Concepts
- **Runtime roll-forward**: .NET's mechanism for finding a compatible installed runtime when the exact requested version is absent. Default policy only rolls forward within the same major version; `--roll-forward Major` widens this to cross-major.
- **App-host launch (`App.exe` / plain `dotnet App.dll`) vs `dotnet exec`**: the roll-forward flag is a property of `dotnet exec`, not of directly invoking the produced apphost exe.

## Architecture / Mechanism
`dotnet <dll>` resolves the target framework moniker recorded in the DLL's `runtimeconfig.json` and looks for an installed shared runtime satisfying it under the DEFAULT roll-forward policy (`Minor`), which will bump patch/minor but never major. If the box only has strictly newer major runtimes (per this session: 9.0/10.0, app targets 8.0), resolution fails outright with exit code 150. `dotnet exec --roll-forward Major <dll>` overrides the policy for that single invocation.

## Implications for Jengo
- When a review task's own build claims "N/N tests pass" via a standalone test-runner DLL (common in small repos without a full test framework, e.g. whatsappbridge's `DawaTest/Program.cs --selftest` self-test harness), and the reviewing session's build machine has since moved to newer default SDKs, do not treat a `dotnet <dll>` launch failure as "can't independently verify" — retry with `dotnet exec --roll-forward Major <dll> <args>` before concluding verification is blocked.
- This is a machine/environment fact (installed SDK versions drift upward over time as the host gets updated), not a code or task fact — expect to hit this again on any older-target repo as the box's default SDKs keep advancing.

## Connections to Existing Knowledge
- Distinct from `headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser.md` (a different no-browser verification substitute) and `multi-layer-header-size-limits-and-restart-service-silent-abort.md` (unrelated infra issue) — both surfaced in the same grep but cover different problems.
- Complements the review protocol's NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS CHECK (a solution-level build succeeding doesn't guarantee an isolated project runs) — this is the sibling gotcha one layer further down: the isolated project can build fine and still fail to *launch* for an unrelated environment reason.

## Actionable Takeaways
- Before reporting "cannot verify test binary, framework mismatch" during a review, always retry with `dotnet exec --roll-forward Major`.

## Update 2026-09-17 — `dotnet test` needs the env var, not the CLI flag

Confirmed on `passwordmanager` (task 3578, TODO-dispatch session, `net8.0` test project, host now
has only 9.0.16/10.0.8 installed — one major runtime further gone than when this doc was first
written): `dotnet test App.Tests.csproj -c Debug` fails with the exact same "You must install or
update .NET to run this application" error the bare-DLL case above describes, but `dotnet test`
has no `--roll-forward` flag of its own to pass through — it's a `dotnet` CLI verb that spins up
`vstest.console`, which in turn launches `testhost.exe` as a child process, and the roll-forward
policy needs to apply to THAT nested launch, not to the outer `dotnet test` invocation itself.
Fix: set the `DOTNET_ROLL_FORWARD=LatestMajor` **environment variable** before the command
instead of trying to find a flag: `DOTNET_ROLL_FORWARD=LatestMajor dotnet test App.Tests.csproj
-c Debug`. This env var is read by every nested `dotnet`-hosted process in the chain, unlike a
CLI flag which only ever applies to the process it's passed to directly. Same underlying
runtime-resolution mechanism as the bare-DLL case, different fix shape because of the extra
process hop `dotnet test` introduces.
