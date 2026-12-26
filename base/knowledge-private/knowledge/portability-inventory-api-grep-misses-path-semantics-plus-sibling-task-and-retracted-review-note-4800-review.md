---
title: A "Windows-only inventory" built by API-name grep misses path semantics; also scan sibling tasks and read PR threads to the end (Jengo Desktop 4800 review)
source: JengoWork task 4800 (board 11, Jengo Desktop), REVIEW dispatch, <github-org>/jengo-desktop PR #51, 2026-10-03
type: pattern
date_integrated: 2026-10-03
tags: [review, portability, mac, path-semantics, strategy-document, sibling-task, pr-thread, closed-issue, gh-token]
relevance_to_jengo: any review of a "what is OS-specific / what breaks on port X" inventory, any strategy document, any claim that cites a closed GitHub issue
---

# Reviewing a portability inventory: four checks that found real gaps in an otherwise accurate document

PR #51 added `docs/mac-and-voice-strategy.md` (Avalonia shell recommendation, inventory of Windows-only
parts, portable voice design). Spot-checks were clean: ~35 `file:line` references, line counts, and a re-run
`dotnet publish -r osx-arm64` (exit 0, 26 entries, 16.5 MB) all matched. The document was still wrong or
incomplete in four ways that only a different kind of check finds. All four were fixed on the PR branch
(commit 2e7021c) and the PR merged (623f410).

## 1. API-name grep finds calls, not assumptions

The author's inventory came from grepping for `DllImport`, `cmd.exe`, `powershell`, `explorer.exe`,
`Registry`, `System.Speech`, `%LOCALAPPDATA%`. That is the right first pass and it produced 17 Host rows. It
cannot find code that is plain, compiling, Windows-shaped .NET:

- `FileOrganizerLogStore.NormalizeFolder` builds a LIKE prefix as `...TrimEnd('\\','/') + "\\"`. On macOS the
  stored sources use `/`, so every source-folder log query and export returns nothing.
- `FileOrganizerExecutionService.IsCrossVolume` compares `Path.GetPathRoot`. On Unix that is `/` for every
  absolute path, so the check is always false and the copy -> hash-verify -> delete-source safety path is
  skipped for moves to or from an external drive.

Both sat inside the file organizer, which the document had put in release 1.0 and described as "already
portable on paper". **Second-pass greps for any OS port:** separator literals (`"\\"`, `'\\'`, `\\\\`),
`GetPathRoot` / `DriveInfo` / drive-letter regexes, `%VAR%` expansion (not expanded on Unix), case-sensitivity
assumptions, `FileShare` locking used as a "file is still being written" probe, `Environment.NewLine`
assumptions in parsed output. A feature declared portable should get this pass before it is scoped into the
first release.

## 2. Scan the board neighbourhood for a near-duplicate task

Task 4802 ("Jengo Desktop voor macOS (a team member) - Host portable + VoiceOS als spraaklaag", `needs input`) was
created two minutes before the 4800 refinement comment, on the same board, from the same meeting. It carries a
different bias: browser-only first step, and VoiceOS instead of a Mac speech engine. Neither the refinement
nor the TODO session nor the document mentioned it. `GET /list/<id>/task` and look at ids within a few of the
task, or created within an hour, before accepting or writing a strategy document; a strategy doc that ignores
an open sibling proposes follow-ups (here T10/T11, ~8 days) that the sibling would make unnecessary.
Related: the cross-task-convergent-PR check in the review prompt covers PRs; this is the same idea one stage
earlier, at the ticket level.

## 3. A later comment can retract an earlier review note - read the PR thread to the end

The document listed "Jengo's own speech output containing the wake word" as an open risk "(the open check on
task 4801)" and put "mute mic while speaking" into follow-up T1. The first review comment on PR #49 had said
that; the post-merge review (third comment, same PR) corrected it: `Speak()` and `Recognize()` run one after
the other on one thread in `VoiceListenerService.RunLoop`, so there is no self-trigger. The author cited the
retracted note. Same family as the stale-comment checks, but the stale text lived in a PR thread, not code.

## 4. "Closed" on a cited issue is not "fixed" - read the maintainer's answer

The document justified "a `net10.0-macos` app cannot be built on Windows" with dotnet/macios #17542
(state: closed). The closing comment (a maintainer, 2023) says the executable cannot be produced on Windows,
but also that such builds are deliberately made to *silently succeed* as a C# compile check. So "compiles on
our Windows dev server: No" was too strong for that option; the correct statement is "no runnable app, but a
compile check". The recommendation survived the correction, but it was the document's single decisive
argument, so its source deserved reading, not just resolving.

## Side finding: <ci-account> token

From a cwd outside any <github-org> repo, `printf "protocol=https\nhost=github.com\nusername=<github-org>\n\n" | git
credential fill` returned `username=x-access-token` and the ambient <ambient-account> PAT
(`gh api user` -> a client-Insights; `gh pr view` on <github-org>/jengo-desktop -> repo not found). The vault
returned the working <ci-account> token. `gh auth switch
--user <ci-account>` only rewrites the global `hosts.yml` active user and still gives 401: all keyring copies are
dead. Always confirm with `gh api user --jq .login` before trusting any PR output.

## Cross-links

[[jengo-desktop-mac-port-strategy-and-parallel-voice-branch-4800]] (the refinement and TODO notes for the same
task) - [[jengo-desktop-interaction-layer-gap-map-vs-heyclicky-voiceos-4797]]
