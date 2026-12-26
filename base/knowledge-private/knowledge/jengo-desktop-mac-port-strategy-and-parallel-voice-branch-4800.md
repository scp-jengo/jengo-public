---
title: Jengo Desktop Mac port - what is actually Windows-only, and the always-listening voice layer already living on an unmerged branch
source: JengoWork task 4800 (board 11, Jengo Desktop), refinement session, 2026-10-03
type: pattern
date_integrated: 2026-10-03
tags: [jengo-desktop, mac, cross-platform, voice, wake-word, system-speech, parallel-branch, git-ls-remote, refinement]
relevance_to_jengo: any ticket about a Mac build, push-to-talk, wake word or "another session is already building X" in jengo-desktop starts from this inventory and from the PR #49 facts
---

# Jengo Desktop Mac port inventory + the voice branch nobody had a ticket for

## Core claim

Task 4800 (meeting 3XZQVL, 2-3 Oct 2026) asked for a Mac version of Jengo Desktop and an
always-listening voice mode. Two facts decided the shape of the refined ticket:

1. **The always-listening layer already existed, unmerged, with no task on the board.**
   Branch `feat/voice-wake-word` (commit 7311efd, 2026-10-03 01:06, git identity `owner`,
   pull request #49) adds `VoiceListenerService` + `CommandService` + `/api/voice/*` + settings.
   Design: local wake-word grammar ("jengo", "hey jengo") on the Windows recognizer, nothing leaves the
   machine until the wake word is heard, then ONE dictated utterance goes through the same
   `CommandService` as a typed command (`TASK:` prefix = background task), reply optionally spoken.
   Default OFF. It uses `System.Speech`, which is Windows-only, so the service is registered only under
   `OperatingSystem.IsWindows()`. The code comment says the transcription step is isolated so Vosk/Whisper
   can replace it - that seam is exactly where a Mac engine plugs in.
2. **The app is much closer to portable than "Windows-only" suggests.** `JengoDesktop.Host` targets plain
   `net10.0`, ~8.3k lines, and by design talks to the Shell only over localhost HTTP (ARCHITECTURE.md:
   "Shell blijft dom"). The WinForms+WebView2 Shell is only ~1.4k lines (TrayApplicationContext 895,
   LauncherForm 220, ApprovalsWindow 133, WorkspaceWindow 117, TrayBadge 55). The launcher UI is a
   Host-served web page; the Shell talks to it with 5 string messages (`hide`, `resize:*`,
   `navigate:settings`, `open-external:https://...`, `workspace:*`).

## Windows-only call sites in the Host (origin/develop @ e24f7c0)

SecretStore (advapi32 CredRead/CredWrite -> Keychain), `cmd.exe /c` wrappers in ClaudeCliWorker,
EnvironmentScanner, RepairEngine, AiRepairService; `powershell.exe` in ScaffoldService and
ScheduledTaskMonitorService (schtasks -> launchd); `explorer.exe /select` in Program.cs; `%LOCALAPPDATA%`
defaults (DataDirectory, `AlertSources`); DesktopControlService (FlaUI/UIA3 Windows UI Bridge - no Mac
equivalent exists); PolicyEngine's Windows deny-list tokens (add macOS ones); UpdateCheckService (MSI);
EnvironmentManifest winget install hints. `Shell` is net10.0-windows (RegisterHotKey Win+J, NotifyIcon).

## Prior architecture decision that constrains the Mac shell choice

PLAN.md "Niet doen": no Electron app that bundles the whole runtime; ARCHITECTURE.md chose WebView2 over
Electron to avoid a second runtime. Any Mac shell option has to respect that or consciously overturn it.
Candidates for the strategy doc: Tauri (system WKWebView), Avalonia, native C# macOS app (.NET for macOS,
Host in-process, direct AVFoundation/Speech access), native Swift. Preliminary lean in the ticket:
native C# macOS shell (unverified - the strategy doc must verify).

## Safety gap worth carrying into any voice follow-up

A spoken command can become a background task run by an agent worker with broad tool permissions.
The policy layer only gates consent for server-initiated data requests, not worker actions - so ambient
audio (a live meeting, TV, someone else saying the wake word) could start real work with no confirm step.
General lesson: voice triggers need a confirm-before-act step. Hold-to-talk is also missing: Win+J uses
RegisterHotKey, which is key-down only.

## Reusable lessons

- **When a ticket says "another session is already building X", run `git ls-remote origin` (heads AND
  `refs/pull/*/head`) right before drafting the spec, not only an early `git fetch`.** In this session the
  early fetch + `git branch -a` showed no voice branch; it was pushed about an hour before the refinement
  finished and surfaced only on a later `ls-remote`. It had no JengoWork task and a human git identity, so a
  board search could never have found it. Missing it would have produced a spec that rebuilt the voice layer.
- **Inspect PRs without `gh` when the <ci-account> token is dead:** `git fetch origin refs/pull/N/head:refs/remotes/pr/N`
  over the SSH remote works; `git diff origin/develop...origin/<branch> --stat` and `git show origin/<branch>:<path>`
  then give the whole change. Merge state: `git merge-base --is-ancestor <sha> origin/develop`.
- **A ticket that spans "structure" + "feature" is cheaper to refine as a strategy-document task when a
  sibling feature is already in flight:** re-scope the ticket around the gaps (portability, fallback, safety)
  and say in the first comment that voice itself is NOT rebuilt.

## Cross-links

[[jengo-desktop-interaction-layer-gap-map-vs-heyclicky-voiceos-4797]] (its "voice MISSING" row is true only for
origin/develop; PR #49 adds it on a branch) - [[jengo-desktop-base-clone-main-stale-vs-develop-trunk]] (read
origin/develop, local checkout is stale) - [[jengo-desktop-node-commands-unconsumed-plus-single-arg-string-constraint]]

## Update 2026-10-03 (TODO dispatch: strategy document written, PR #51)

**Premise correction.** PR #49 is NOT unmerged any more: squash-merged 2026-10-02T23:10Z (f95a66e) and hardened by
PR #50 (b14ade3, mic opt-in CSRF guard). The strategy document was written against develop b14ade3; voice there =
Windows `System.Speech`, default off. The "unmerged" wording above (and in the ticket text) is stale.

**Decision made in docs/mac-and-voice-strategy.md (<github-org>/jengo-desktop PR #51, in review).** Mac shell =
Avalonia 12 + `Avalonia.Controls.WebView` (MIT, WKWebView on macOS), Host in-process. This overturns the ticket's
native-C#-macOS lean. The deciding fact is the agent build loop, not UI quality: orchestration runs on a Windows
server, and a `net10.0-macos` app cannot be built on Windows (dotnet/macios#17542; each workload release pins an
Xcode version). Verified here: `dotnet publish src/JengoDesktop.Host -r osx-arm64` exits 0 (17 MB, bundles
`libe_sqlite3.dylib`), and a throwaway Avalonia 12.1.3 + WebView 12.1.0 spike (tray, borderless topmost window,
`NativeWebView`) also publishes for osx-arm64 from Windows (30 MB). Compile-only: nothing was run on a Mac.
Written kill criteria for a 2-3 day Mac spike (session cookie survives restart, script results come back,
launcher focus/hide, notification click) with fallback = native C# macOS shell on the same extracted ShellCore.

**Non-obvious facts worth reusing**
  (`SecretStore.cs:100`, `Program.cs:108-122`): on a Mac without a Keychain adapter, API keys silently stay in
  settings.json.
- `CliProcess.Build` wraps every non-rooted executable in `cmd.exe /c` (`ClaudeCliWorker.cs:176-180`): the Mac
  replacement is the login shell, because a Finder/Dock-launched app has a minimal PATH.
- `TrayApplicationContext.cs` (895 lines) holds 9 polling methods and 17 notification calls: portable logic in a
  Windows-only project. Extracting a shared `ShellCore` is the prerequisite for any C# Mac shell option.
- Confirm-before-act already has its building blocks: `TaskStore.Create(..., status: WaitingApproval)`,
  `NextPending()` only takes `Pending`, and the tray already notifies "Jengo needs you" on `WaitingApproval`.
  Missing: a `Source` (typed/voice) on commands, a generic confirm endpoint (only `/cancel` exists), a UI button.
- Task 4797 is marked done but its planned `docs/interaction-layer-evaluation.md` is not on develop; only the
  attachment `findings_4797_heyclicky_voiceos.md` exists.

**Self-corrections made before the PR left draft.** (1) I first wrote that Tauri `eval` cannot return script
results; docs.rs shows `Webview::eval_with_callback`, so that row was wrong and was removed. (2) Microsoft's macOS
publishing page lists `com.apple.security.cs.allow-jit` and an Apple Developer account for signing and
notarization but does not literally say notarization is mandatory; the sentence was reworded.

**Lesson.** In a comparison table, negative capability claims about a competing tool ("X cannot return a result")
are the cheapest to verify and the most damaging if wrong. Check each against the primary docs before the table
ships, and keep the recommendation's reasons independent of any single such claim.

Follow-ups T1-T13 are proposed in the document (not created without the owner's go). Related:
[[jengo-desktop-interaction-layer-gap-map-vs-heyclicky-voiceos-4797]],
[[jengo-desktop-datadir-override-repairengine-gap-658]].

## Update 2026-10-03 (REVIEW dispatch: PR #51 corrected and merged, task -> testing, review_confidence 70)

Review found the document accurate on every `file:line` it cited but incomplete or wrong in four places, fixed in the PR
branch (2e7021c) before the squash merge (623f410): organizer rows H18/H19 (backslash prefix in `FileOrganizerLogStore`,
`GetPathRoot` cross-volume check) added to the inventory, the retracted "own speech re-triggers the wake word" claim
removed, the native-C# "cannot compile on Windows" cell aligned with its own source (#17542), and sibling task 4802
(browser-only first step, VoiceOS for Mac voice) cross-referenced as section 7.5. The four review lessons are in
[[portability-inventory-api-grep-misses-path-semantics-plus-sibling-task-and-retracted-review-note-4800-review]].
Still open for the owner: shell choice, 4802's questions, creating T1-T13; everything macOS run-time stays unverified.
