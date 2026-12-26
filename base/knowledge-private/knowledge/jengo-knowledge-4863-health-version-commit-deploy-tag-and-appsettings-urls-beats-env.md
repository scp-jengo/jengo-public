---
title: Jengo Knowledge 4863 - version + commit on /api/health, deploy.py guards and tag-after-verify; appsettings Urls beats ASPNETCORE_URLS
source: JengoWork task 4863 (board 86), PR #44 on <github-org>/jengo-knowledge, 2026-10-04
type: project
date_integrated: 2026-10-04
tags: [jengo-knowledge, board-86, deploy, versioning, task-4863, task-4519, task-4864]
relevance_to_jengo: whoever deploys JK or merges 4864 / PR #44; anyone running a throwaway JK instance locally
---

# 4863: real version and commit on /api/health

- **Design:** `VERSION` file = major.minor. `deploy.py` stamps `-p:Version=major.minor.<git rev-list --count HEAD> -p:SourceRevisionId=<sha>`;
  `BuildInfo` parses the assembly InformationalVersion (`<ver>+<sha>`); `/api/health` returns `version` + `commit`. csproj falls back to
  `major.minor.0` (reads ../VERSION) for plain builds, so there is no hand-written constant anywhere.
- **Tag only after a real deploy:** `deploy.py` only builds and prints manual upload steps (the real uploader `_deploy_ssh.py` is not in the
  repo), so tagging is a separate `python deploy.py tag` that compares live `/api/health` with `git rev-parse HEAD` and the computed version,
  and refuses on any mismatch. Live was still 1.0.0 with no commit field, so the refusal was exercised for real.
- **Stacked on an unmerged branch:** the refinement correction said part of this lives on `feat/4519-deploy-version` (task 4864 merges it).
  The branch was cut from it and the PR targets develop, so it carries the 4519 commit until 4864 lands. Merge 4864 first.
- **Trap:** JK's `appsettings.json` sets a fixed `Urls` binding, which beats `ASPNETCORE_URLS`. A throwaway run with only
  `ASPNETCORE_URLS` tried to bind the live service's port (failed, address in use). Use the `Urls` env var (`Urls=http://<ip-address>:<free>`)
  plus `ConnectionStrings__Default` and `FileStorage__Root` pointing at scratch paths.
- Lane path on board 86 again: busy -> comment -> review + implementation_confidence in one PUT worked first time.
- Not done: first real deploy + first tag (needs the owner's go).

Connections: [[marketing-machine-lou-board86-dependency-chain-and-demo-walkthrough-refinement-4858]]
