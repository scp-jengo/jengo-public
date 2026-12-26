---
title: Self-deploy pipelines must verify build freshness, not trust exit codes
source: task 869egd1h6 (jengo-agi, SelfDeployService), 2026-08-10 incident on the dev server
type: pattern
date_integrated: 2026-08-10
tags: [self-deploy, dotnet-publish, msbuild-incremental, robocopy, exit-code-trust, deploy-freshness]
relevance_to_jengo: jengo-agi self-redeploys itself onto the same server every session runs
  on — a silent stale-deploy bug here is maximally self-referential: it can leave the
  orchestrator running old code while genuinely believing (state-file-wise) it deployed new
  code, with no signal anywhere that anything is wrong.
---

# Self-deploy pipelines must verify build freshness, not trust exit codes

## Core Claims

1. `dotnet publish` (and MSBuild's incremental build generally) exits 0 for a genuine no-op
   "nothing needed recompiling" run just as happily as for a real fresh build — a zero exit
   code proves the tool didn't error, not that it did the work you think it did.
2. `robocopy` exit codes 0-7 are ALL success codes, including exit 0 ("source and
   destination already identical, nothing copied") — a low exit code proves the copy
   operation didn't fail, not that anything was actually copied.
3. Both of these are legitimate, well-documented tool behaviors, not bugs in the tools — the
   bug is in a caller that conflates "the tool exited cleanly" with "the artifact I care
   about was freshly produced."
4. A best-effort cleanup step (`git clean -fdx` before a build) whose result is discarded
   entirely removes the one thing that would have prevented the stale build in the first
   place, and removes it silently — no log line, no signal, nothing to grep for after the
   fact.
5. The fix is a freshness *proof*, not a freshness *assumption*: compare a produced
   artifact's own timestamp against a timestamp captured before the operation that was
   supposed to produce it, at every layer that could independently go stale.

## Key Concepts

- **Incremental build up-to-date check**: the .NET SDK's `CoreCompile` target skips
  recompilation when it believes no compile input is newer than the cached output. This is a
  legitimate performance optimization for normal edit-build-run loops. It becomes a landmine
  when a caller assumes "ran to completion, exit 0" == "recompiled everything I expect."
- **Robocopy's copied-vs-skipped distinction**: robocopy is idempotent by design (skips files
  that are already size+timestamp identical). This is exactly right for mirroring, and
  exactly wrong to trust as "was file X actually delivered" without an explicit check.
- **Freshness gate**: a check that compares an artifact's own mtime (or hash) against a
  timestamp captured *before* the step that was supposed to (re)produce it, and aborts the
  entire pipeline (no downstream side effects — no state write, no service restart, no
  version tag) if the artifact predates that timestamp.

## Architecture / Mechanism

The 869egd1h6 incident chain, in order:

1. `SelfDeployService`'s isolated build worktree is created once and reused forever across
   every self-deploy run (by design — avoids re-cloning). This means bin/obj from the
   *previous* successful build are always present when a new deploy starts.
2. `git checkout --detach <sha>` + `git reset --hard <sha>` correctly update tracked source
   files — but git only rewrites files whose *content* changed, so it says nothing about
   bin/obj (untracked, gitignored).
3. `git clean -fdx` is the step meant to remove bin/obj. Its result was discarded entirely
   (`await RunProcessAsync(...)` with no `Ok` check) — a silent failure (e.g. a file locked
   by a lingering Roslyn build-server handle) leaves the previous build's compiled output
   sitting there with a *newer* wall-clock mtime than freshly-checked-out source files that
   simply didn't need rewriting.
4. `dotnet publish` runs its incremental up-to-date check, decides the cached output is still
   valid, and copies that (stale) output into a brand-new staging folder. It exits 0. The
   caller's only check was `RunProcessAsync.Ok` (exit code == 0) — true, and useless here.
5. `self-deploy-helper.ps1` robocopies staging → the live deploy target with `/E /XF
   <runtime-owned files>`. Since staging is (unknowingly) identical to what's already
   deployed, robocopy correctly skips 92 of 93 files (including the main DLL) as
   already-identical, copies one small unrelated file, and exits with code 1 (< 8 = success
   by robocopy's own convention).
6. The helper's only gate was `$copyExitCode -lt 8` — true, so it recorded the new commit sha
   into `self-deploy-state.json` even though the live binaries never changed.

End state: `DeployedCommitSha` says the new commit, the actual running process is still the
old build, and nothing anywhere logged an error.

## Implications for Jengo

- **Never trust a build/copy tool's exit code as proof of the *content* outcome you actually
  care about, only as proof of the *absence of an error*.** These are different claims and
  conflating them is the entire bug class.
- **A "best-effort, not fatal if it fails" comment on a cleanup step is a silent single point
  of failure if nothing downstream verifies what that step was supposed to guarantee.** Best-
  effort is fine IFF something later independently re-verifies the invariant the best-effort
  step exists to establish.
- **This generalizes beyond self-deploy**: any pipeline stage that reuses a persistent
  working directory across runs (a CI cache, a shared build agent, a reused Docker layer, an
  incremental Docker build context) has this exact failure shape available to it. The general
  defense is: capture `startUtc` before the step, and after the step, assert the artifact's
  own timestamp (or content hash) is newer than `startUtc` — not merely "the tool said OK."
- **Defense in depth beats a single check**: this fix added freshness verification at THREE
  independent layers (force-delete bin/obj as a stronger substitute for best-effort clean,
  a build-side mtime gate before ever tagging/launching the helper, and a copy-side
  pre/post-mtime-delta gate before ever writing state) specifically because each layer could
  independently be the one that goes stale — a single check at only one layer would have
  caught this specific incident but not every variant of it.
- **A naive "does X now equal Y" equality check is not the same as "did X get copied to
  equal Y just now."** When testing the robocopy fix, an equality-only check (`target mtime
  == staging mtime`) passed trivially in the stale-scenario simulation, because staging
  itself was a stale re-copy that already equalled the (equally stale) target *before* the
  copy ran. The correct check compares pre-copy vs. post-copy target state, not just
  post-copy target vs. staging.

## Connections to Existing Knowledge

- Same underlying trust-the-wrong-signal shape as
  `merged-pr-grep-verification-misses-wrong-test-assertions.md` (a green signal — clean grep,
  or here, exit code 0 — doesn't mean the specific claim you need it to prove is true).
- Complements `headless-orchestration-no-browser-mcp-transient-playwright-install.md`'s family
  of "verify via direct evidence, not the tool's own summary" patterns, applied to build
  tooling instead of UI/API verification.
- Reviewer-side companion: `headless-verify-detached-deploy-helper-live-invocation-bogus-pid.md`
  documents how the PR review that merged this fix independently re-proved it by invoking
  `self-deploy-helper.ps1` directly against synthetic fixtures (bogus PID bypasses the
  process-exit wait) rather than trusting the implementer's own "simulated in a temp
  fixture" claim.

## Actionable Takeaways

- When reviewing any deploy/build/copy pipeline: find every `if (exitCode == 0)` /
  `if ($LASTEXITCODE -lt N)` gate that precedes an irreversible or state-recording action,
  and ask "what does this exit code actually prove, vs. what am I trusting it to prove?"
- For any pipeline stage reusing a persistent directory across runs: prefer forcing a known-
  clean state directly (delete the generated-output directories) over trusting a "clean"
  command's own success signal, especially on Windows where file locks from a lingering
  background process (build servers, indexers, AV) are a real and common failure mode.
- Add a freshness/identity check keyed on the artifact itself (mtime vs. a `start` timestamp
  captured before the step, or a content hash comparison) as the actual gate for any
  "did this deploy really deploy" question — never the wrapping tool's own exit code.
