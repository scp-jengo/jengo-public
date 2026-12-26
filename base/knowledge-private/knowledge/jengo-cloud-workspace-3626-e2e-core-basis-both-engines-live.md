---
name: jengo-cloud-workspace-3626-e2e-core-basis-both-engines-live
description: Live E2E acceptance of the core+starter basis on both the Claude and Codex engine (task 3626) — engine-agnostic AGENTS.md contract, headless codex exec pattern, safe live config-flip+restart, and the recurring profile-delete guard
metadata:
  type: project
---

Task 3626 (JengoWork board 31, jengo-cloud-workspace) proved the new
core+starter basis end-to-end: fresh throwaway tenant → provider link →
installation session → operational, on **both** AI engines, with knowledge
retention proven across sessions. Confirmed live on the shared Windows dev
VPS (this same box — see
the dev-server-is-localhost note).

## Engine-agnostic contract: core/AGENTS.md

`jengo-workspace-core`'s `core/AGENTS.md` is the entry point for any
non-Claude engine and is a deliberate mirror of `CLAUDE.md`: same startup
order (MISSION_CONTROL.md → RULES.md → workspace/identity/IDENTITY.md →
workspace/knowledge/MEMORY.md → OPEN_LOOPS.md → installation state check),
same rituals (memory hygiene, wrap-up log + workspace commit). `jengo-codex.bat`
just tells `codex` to "read AGENTS.md in this directory and follow its
startup order" — there is no separate "install" session kind for Codex (that
kind is Claude-only, via `jengo-install.bat`); the SAME `codex` kind session
picks up an in-progress installation because the startup-order check lives in
AGENTS.md itself, not in a kind-specific wrapper.

**Headless Codex test pattern** (mirrors `claude -p`/`--resume`):
```bash
CODEX_HOME="C:/Users/<user>/.codex" codex exec \
  --dangerously-bypass-approvals-and-sandbox --skip-git-repo-check \
  -C "C:/Users/<user>/jengo" --json -o out-final.txt "<prompt>" > out.jsonl 2> err.txt
```
`-C` sets the working root (point it at the JENGO_ROOT parent so both
`core/` and `workspace/` are reachable by relative path in the prompt); auth
lives in `~/.codex/auth.json` and resolves via `CODEX_HOME` (or
`HOME`/`USERPROFILE`), same existence-only-check convention as Claude's
`~/.claude/.credentials.json`. The `--json` output is one JSON object per
line with an `item.item_type` of `command_execution` for every shell call —
grepping those is how you PROVE the agent actually read the startup chain in
order, rather than trusting the final answer alone. In this run codex read
AGENTS.md → MISSION_CONTROL.md → RULES.md → IDENTITY.md → MEMORY.md →
OPEN_LOOPS.md → installation/state.json → world/*.md → logs/, then
self-committed its own session-log append — full parity with a Claude
session's own wrap-up ritual, once the git-identity bug below was fixed.

## Real bug found + fixed: git init identity was one-shot, not persistent

`provisioner.js`'s core-layout provisioning did
`git init -b main && git -c user.name=X -c user.email=Y add -A && git -c ... commit`
— the `-c` override only applies to that one invocation. Any LATER commit in
`workspace/` (an agent's own wrap-up commit, run without `-c`) failed with
"please tell me who you are". Fixed by switching to a persistent
`git config user.name/user.email` right after `git init`. Regression test
must isolate `HOME`/`USERPROFILE` (`GIT_CONFIG_NOSYSTEM=1` + a scratch HOME)
from the test machine's own global git identity, or it passes against the
broken code too by accident (a fresh provisioner-Windows-account never has a
global `.gitconfig`, but the CI/dev machine running the test usually does).

## Safe pattern: live-flip a global provisioner config value to test versioning

`CFG` in `provisioner.js` is read ONCE at process start
(`JSON.parse(fs.readFileSync(CFG_PATH))`) — there is no per-request override
for `workspaceCore.version` at provision time (the `core-upgrade` admin route
DOES accept a `body.version` override, but initial `create` does not). To
provision a throwaway workspace pinned to an OLDER core tag for an
upgrade-path test: edit `provisioner-config.json`'s `workspaceCore.version`,
kill the specific PID owning the provisioner's port (`Stop-Process -Id <pid> -Force`,
never an image-name kill — this host runs ~15 other node.exe processes, one
per real teammate's own per-user backend on its own port), relaunch via
`start-provisioner.cmd`, provision, then revert the config and restart again
before running the real upgrade. **Verify safety both times** with
`netstat -ano | grep LISTENING` on the real teammates' ports —
their PIDs must be unchanged before AND after, proving the admin-provisioner
restart never touched any live per-user backend process (those
are separate Windows-scheduled-task-spawned processes, not children of the
admin provisioner). Confirmed twice in this session with zero disruption.
This is the same category of live, reversible, zero-cost config action as
flipping `workspaceCore.enabled` — established precedent, not something that
needs a fresh go-ahead each time within this task chain
(see [[jengo-cloud-workspace-2988-predecessor-testing-status-was-generic-healthcheck-not-completion]]
for the general "flip → restart → verify → revert" shape).

## Recurring gap: Windows profile directories won't delete after deprovision

`deprovision` disables the Windows account + revokes vault/taskmanager keys
but deliberately leaves files on disk ("voor forensiek/herstel"). Actually
removing the profile directory afterward hits a real OS-level lock: both
`Win32_UserProfile.Remove()` (CIM) and `reg unload` on the leftover `HKU`
hive fail with access-denied/file-in-use, even with zero processes running
under that account. This is NOT new to 3626 — the exact same guard blocked
removal of the `Coretest` profile from task #3623 first. Filed as followup
task #3782 (along with a one-time `EPERM` race on a brand-new account's
`.jengo/taskmanager.key` write, non-deterministic — happened for one
throwaway account and not an identically-created sibling minutes apart).
Don't re-diagnose this from scratch on a future task in this chain; it's a
real, reproducible, low-priority Windows/AV quirk on this specific host, not
a code bug in the deprovision route itself.

## Knowledge retention proof pattern

Across BOTH engines, the actual proof isn't "the agent remembered" in the
conversational sense — it's that a brand-new session/thread/engine with ZERO
shared conversation history (different Claude session-id, or an entirely
different CLI/vendor) correctly recalls facts that only exist in
`workspace/world/*.md` + `MEMORY.md`. Codex, in particular, has structurally
no access to Claude's own conversation history, so a single correct Codex
answer is already strong "cross-session" proof by construction — the
interesting verification is the JSONL trace showing it independently
re-derived the answer from the SAME files a Claude session had written,
not that it happened to phrase things similarly.
