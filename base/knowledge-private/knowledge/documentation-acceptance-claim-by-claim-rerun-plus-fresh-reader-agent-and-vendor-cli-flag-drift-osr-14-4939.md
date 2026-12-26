---
title: Documentation acceptance = re-run every claim, then let a fresh reader try it; vendor CLI flags drift (Codex dropped --full-auto) - OSR-14 (4939)
source: task 4939 (OSR-14 documentation set, owner/jengo PR #2), 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [documentation, verification, acceptance-criteria, sub-agent, codex, vendor-drift, osr, open-source]
relevance_to_jengo: the task's acceptance criterion ("an unfamiliar user can install and understand the system from docs alone") cannot be tested by the author; a prior session left a polished but unverified draft whose claims looked right and were partly wrong.
---

# How the OSR-14 documentation set was made trustworthy

## Situation

A previous session had written a large documentation set (15 docs) and died before verifying it (its own log said "Verified: not yet"). The text read well. Reading it was not enough.

## What worked

1. **Re-run every documented command and factual claim** instead of proofreading: real installs under Windows PowerShell 5.1 and 7, launcher against stand-in `claude`/`codex`/custom programs, the update procedure end to end on a scratch distribution (autocrlf both ways), counts (95 files per instance, 19/13/7 files per knowledge folder), the garbled-dash line counts. About 17 statements were wrong or stronger than the evidence (e.g. "launcher reads jengo.yaml", "repo is public", "guaranteed learning loop", a made-up "ten repositories", a vendor-behaviour claim nobody had checked).
2. **A negative test for each checker you ship**: `check-docs.py` was run against copies with 5 planted defects (missing file, broken link, bad anchor, orphan doc, bad VERSION) and had to fail.
3. **Independent fresh reader, foreground sub-agent**: gave it only the doc folder, a scratch install path, hard safety rules (never run `jengo.bat`/`claude`/`codex`) and 8 comprehension questions plus a critique request, no conclusions of mine. All its install checks matched; its critique found things the author cannot see: a placeholder clone URL for a private repo, no security contact, example tags that do not exist, undefined jargon, two docs listing startup files differently, phrases stronger than the status page. ~2 minutes, ~127k tokens. Worth it for "understandable from docs alone" criteria; do not give it your answers.
4. **Check sibling open PRs before filing a follow-up**: the Codex defect I found was already fixed in the open OSR-13 PR, so the docs point at it and no duplicate task was filed. Only the PowerShell 5.1 encoding defect (not fixed anywhere) got a task.

## Vendor CLI flag drift (Codex)

The distribution's `jengo.bat` mapped `--unsafe` to `codex --full-auto`. Codex CLI 0.153.4 rejects it (`error: unexpected argument '--full-auto' found`, also for `codex exec`); the explicit equivalent is `--sandbox workspace-write --ask-for-approval on-request`. Lesson: a documented vendor flag is a claim with a version. Verify with `<cli> <flag> --help` against the installed version, and write the version into the docs next to the claim. (`claude --dangerously-skip-permissions`, `--append-system-prompt`, `--model` were still valid on 2.1.295.)

## Reuse

For any "docs must stand alone" or "release readiness" task: (a) list claims, re-run them, record version + date on a status page that separates verified / reported / unverified; (b) ship checker + negative test; (c) one foreground fresh-reader pass; (d) put owner decisions (license, security contact, files to strip before publishing) into the release checklist instead of leaving them implied.

Related: [[testing-a-generated-jengo-bat-by-bare-name-runs-the-host-launcher-no-default-cwd-in-exe-path-4939]], [[osr-11-4936-optional-remote-lives-in-git-config-not-tracked-files-single-commit-invariant]], [[osr-07-4932-generic-tooling-extraction-hooks-off-by-default-live-checked-claude-code-hooks]].
