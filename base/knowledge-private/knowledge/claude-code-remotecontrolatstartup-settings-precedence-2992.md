---
title: remoteControlAtStartup settings-key semantics + verify-the-config-literal review pattern
task: 2992
repo: <github-org>/jengo-cloud-workspace
date: 2026-09-09
---

## What this documents

Two things, confirmed while reviewing PR #22 (jengo-cloud-workspace, task 2992):

1. **`remoteControlAtStartup` is a real, documented Claude Code `settings.json` key**
   (https://code.claude.com/docs/en/remote-control#enable-remote-control-for-all-sessions),
   with load-bearing precedence semantics that matter for any provisioning/config-seeding code:
   - Setting it to `true` only takes effect from **user-level** (`~/.claude/settings.json`) or
     **managed/org** settings.
   - **Project-level or local settings** (`.claude/settings.json`, `.claude/settings.local.json`)
     can set it to `false` (which is honored — turns auto-connect off even over a managed `true`),
     but a project/local `true` is **silently ignored** — "so a checked-in file can't turn on
     Remote Control for everyone who opens the repository."
   - This means: if you want to force Remote-Control-on-startup for a user (e.g. at account
     provisioning time), you MUST write it to that user's own `~/.claude/settings.json`
     (`%USERPROFILE%\.claude\settings.json` on Windows). Writing it into a project-level
     `.claude/settings.json` template is a silent no-op for `true`.

2. **Review pattern: verify a PR's core config-key/API-literal claim against live docs, don't
   just trust that the PR's own explanation reads as reasonable.** PR #22's entire fix (seeding
   `remoteControlAtStartup: true` into new users' settings.json to close a real Remote-Control
   auto-connect gap) hinges on that literal key name and its precedence rules being correct — a
   typo'd or hallucinated key name, or a wrong assumption about which settings level can force
   `true`, would make the "fix" a complete, silent no-op with zero test failure (unit tests only
   assert the file gets written with the right JSON shape, never that Claude Code actually
   honors that key at that level). This is the same failure shape as several checks already in
   the review checklist (a made-up endpoint, a stale API assumption) but specific to **trusting a
   settings/config key literal**: cheap to verify via `WebFetch` against the vendor's own docs
   before approving, expensive to discover later (only shows up as "the phone app still doesn't
   see new sessions" weeks after merge, with no error anywhere).

## Why this generalizes

Any jengo-* project that provisions or configures Claude Code (jengo-cloud-workspace's portal
provisioner, the watchdog, onboarding wizards, jengo.bat/jengo-codex.bat itself) may need to set
this or a similar startup-behavior key again. Future reviews of PRs touching `.claude/settings.json`
generation code should re-verify the exact key + level semantics live rather than assuming a prior
PR's claim (including this one) is still accurate, since Claude Code's own settings schema can
change between releases.

## Cross-references

[[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] — same repo, prior spike (#1152)
into remote-control unattended flow that this task's research supersedes/updates.
