---
description: "TaskManager full test-suites moeten ALTIJD remote op dev-server draaien (nooit lokaal op USB-HDD). Runner: scripts/server/run-tests-remote.py (taak 5960, board 3)."
tags: [taskmanager, tests, devserver, remote, performance]
updated: 2026-10-21
---

# Testsuites remote op dev-server (taak 5960)

## Regel

Lokale machine (E: = USB-HDD) is te traag voor volledige test-suites (3000+ tests, uren delay,
valse failures bij parallelle agent-runs). the owner beslissing 19-10.

- **Volledige suite**: ALTIJD via `python E:\projects\taskmanager\scripts\server\run-tests-remote.py`
- **Gerichte filter** (1 klasse/test): mag nog lokaal met `dotnet test --filter "ClassName"`

## Hoe werkt de runner

Script `scripts/server/run-tests-remote.py`:
1. SSHt naar de dev-server (vault = `jengo_vault.dev_ssh()`)
2. Maakt throwaway worktree aan in `C:\buildagents\taskmanager-testruns\<run-id>`
3. Fetcht de gevraagde branch/SHA (`--ref task/5960` of `--ref origin/develop`)
4. Draait `dotnet test -- xunit.parallelizeTestCollections=false` + vitest
5. Parst TRX-bestand, logt samenvatting lokaal + optioneel als task-comment

Lock-file `C:\buildagents\.testrunner.lock` op de dev-server: max 1 run tegelijk.

## Typisch gebruik (vanuit de worktree)

```powershell
# Volledige suite op huidige feature-branch:
python E:\projects\taskmanager\scripts\server\run-tests-remote.py --ref task/5960 --task-id 5960

# Develop branch testen:
python E:\projects\taskmanager\scripts\server\run-tests-remote.py --ref origin/develop

# Alleen backend:
python E:\projects\taskmanager\scripts\server\run-tests-remote.py --ref task/5960 --skip-frontend

# Lokale filter (snelle check, geen vereiste voor PR):
dotnet test E:\projects\taskmanager\TaskManager.Api.Tests --filter "PlanBlockedLane" -c Release
```

## Infra

- Health service: `TaskManagerTestRunner` NSSM service op poort 5960
- Watchdog: geregistreerd in `C:\ops\watchdog\services.json` op dev-server
- Setup (eenmalig na eerste deploy): `python scripts\server\setup-test-runner.py`
- Resultaat lokaal: `E:\projects\taskmanager\test-results-remote.json`
