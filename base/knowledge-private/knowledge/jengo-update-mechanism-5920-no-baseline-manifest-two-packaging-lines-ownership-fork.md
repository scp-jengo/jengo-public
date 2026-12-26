---
title: Jengo update mechanism for ZIP installs (task 5920) - what already exists, the missing baseline manifest, and the ownership fork between two packaging lines
source: task 5920 (JengoWork board 87, Jengo Open Source Release), backlog refinement 2026-10-19, meeting IJ8QZX
type: discovery
date_integrated: 2026-10-19
tags: [jengo-distribution, osr, installer, updater, zip-install, jengo-workspace-core, versioning, refinement]
relevance_to_jengo: Any build task for `jengo update`, the installer manifest, release packaging (OSR-17) or the course starter ZIP starts from these facts instead of re-searching.
---

# Update mechanism for ZIP-installed Jengo: facts found while refining

## The ask
Meeting IJ8QZX (2026-10-19, transcript `C:\meeting\transcripts\meeting-IJ8QZX-2026-10-19.md`): the owner builds a course; students download a "Jengo Workspace starter kit" ZIP, unzip it, start Jengo. Jengo changes continuously, instances carry their own personality, machine info and knowledge domains, and there are "multiple sources of updates". He also wants the course (and the install/update itself) usable by a coding agent: "just type into Jengo itself". The task text says "5+ instances" (his laptop, dev server, prod server, a client project, a team member).

## What already exists (do not search for it again)
- `owner/jengo` (private, trunk `main`): `docs/UPDATING.md` is a manual, tested patch recipe (`git diff old..new -- baseline`, `git apply -p2 --reject`) and says "Release 1 has no updater". `docs/VERSIONING.md` (semver, instance layout and installer parameters are the versioned interface, pre-1.0 may break), `docs/DISTRIBUTION_VS_INSTANCE.md` (copy-once: the instance owns every file after install, new git history, no link back).
- **The concrete gap:** `installer/install.ps1` / `install.sh` write only `distribution_version`, `distribution_commit` ("unknown" when installed from a ZIP), `installed_from`, `installed_at` into `jengo.yaml`. No per-file hashes. A ZIP install therefore has no base version to compare against, which is what a three-way update needs. UPDATING.md has a "find the newest commit before installed_at" workaround that needs a git checkout of the distribution.
- **Second packaging line:** `<github-org>/jengo-workspace-core` (local `<jengo-root>-workspace-core`, tags v0.1.0, v0.2.0, v0.2.2) splits `core/` (read-only, replaced whole by tag overlay, version in `.core-version`) from `workspace/` (owner's own git). The cloud-workspace provisioner does the swap (`core-upgrade`, proven 2026-09-24, see the 3901 notes). A student with only a ZIP has no provisioner.

## The fork (posted as A/B/C on the task, A recommended)
- A: record a sha256 manifest at install, per-file three-way update on the current layout (edited core files kept, new copy beside them).
- B: adopt the core/ + workspace/ split for the distribution. Simplest, but the layout is a versioned interface, so it is cheaper before the first release than after.
- C: A for the distribution, leave workspace-core alone, converge later.
Unknown: which of the two repos the course ZIP is built from (the course page was not fetchable from the host with curl). Node.js is a course prerequisite (transcript line "you already have Node.js"), so a Node updater avoids requiring Python and avoids writing the logic twice for PowerShell and bash.

## Design rules worth keeping (from reading the docs, written into the task)
- An update changes the agent's rules and identity files, so it must be explicit (never automatic), show what changes first, and keep user-edited files. The distribution doc promises "nothing phones home"; an update check must therefore be opt-in.
- The updater must be provable by a scripted scenario on a scratch ZIP install (unchanged file replaced, edited file kept with a sibling copy, user files untouched, rollback restores), not by a paper design.

## Process lessons
- Pre-seeded scores: the raw task already carried value 55 / effort 34 / urgency 21 / intent_confidence 88 from some earlier step. Only intent_confidence is the refiner's to overwrite (set to 62 with a reason); the rest were left alone, which means effort 34 may overstate a design-plus-proof scope.
- Meeting id to transcript: `ls C:\meeting\transcripts | grep <ID>`. A `grep -rl <ID> /c/meeting` over the whole folder exceeded the 120 s tool timeout and went to the background. The "seq:115-133" in task text are message sequence numbers, not line numbers; grep the keywords (zip, update, versie, a team member) instead.
- Creating a worktree of the diverged `jengo-knowledge-private` remote tip takes minutes (tens of thousands of files); run it in the background and do other work meanwhile.

## Not verified
The course page and its starter ZIP; whether the five existing private copies should be adopted by the same updater (assumed out of scope, git-based full editions); any real update run.
