---
title: A task that cites E:\projects paths can be dispatched to a host that has no E: drive
source: JengoWork task 4994 (IAM System board 44), 2026-10-05
type: discovery
date_integrated: 2026-10-05
tags: [dispatch-host, paths, e-drive, secrets-sweep, zero-tolerance-rule-7, vault, iam-system]
relevance_to_jengo: a "fix these loose scripts" task is unfulfillable when the files live on the machine that filed the task, not on the machine the orchestrator dispatches to; checking the host first saves a long search and prevents a false "done"
---

# Task cites E:\projects paths, dispatch host has no E: drive (task 4994)

## What happened
Task 4994 ("remove plaintext dev-server password from `E:\projects\iam_deploy.py` / `iam_start.py`
/ `iam_sftp_upload.py`, sweep `E:\projects` root") was dispatched to the dev server
(the dev server). That host has **only a C: drive** (`fsutil fsinfo drives` ->
`C:\`, `Get-Volume`, `Test-Path E:\projects` -> False, `net use`/`subst` empty). No `iam_deploy.py`,
`iam_start.py` or `iam_sftp_upload.py` exists anywhere on it. The scripts live on the machine
that ran the 2026-10-05 IAM deploy session - the owner's own machine, whose layout is the old
`<jengo-root>\...` one.

## Why it is easy to miss
- The task text says "on the orchestration machine", which reads as "this host".
- `jengo-registry-machine/JENGO_PATHS.json` (`jengo_root: <jengo-root>`) and many docs and scripts
  still describe the E: layout. Even `deploy-jengo-commerce.py` (the task's own reference for how to do
  the vault lookup) hardcodes `<jengo-root>\jengo-system-private\tools\vault-api.py` and would
  fail with FileNotFoundError on this host.
- `Glob`/`find` over `C:\projects` (550+ dirs) times out (Glob 20 s, Git Bash `find` 120 s), so
  "I searched and found nothing" costs minutes before it means anything.

## What to do (order)
1. `Test-Path <drive>:\<root>` first. If the drive/root is absent, the files are on another machine.
2. Still sweep this host's analogous locations for the same secret literal (depth-limited: root-level
   files first, e.g. `C:\projects:0`, `C:\Temp:0`, `C:\scripts`), because a session may have written
   copies here too. A deep scan of `C:\Temp` (28k files) took ~25 minutes - depth-limit it.
3. Do not edit or claim success for files you cannot reach. Ship what is portable (here:
   `jengo-system-private/tools/find-secret-literal.py`, report-only, never prints the secret, docstring
   has the vault-lookup snippet with a two-root `E:`/`C:` fallback), comment plainly, route to
   `needs input` + `HUMAN_ONLY:`.
4. When searching for a vault credential's value, check its character classes first (length, specials
   such as backslash/quote/`$`, non-ASCII): a secret with those appears escaped in Python/JSON/shell
   source and a plain-literal grep silently misses it. The credential in question had no escapable characters.

## Related
- `dev-server-is-localhost` (memory): the dev server IS the dispatch host.
- Zero-tolerance rule 7 (never commit credentials): loose files outside a repo still count.
- A remote URL in a shared clone can embed a token; use an SSH alias instead (`git remote set-url origin <alias>`).
