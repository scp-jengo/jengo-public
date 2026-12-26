---
title: Engine hooks 5698 - fixing the E: paths is not enough, no hook is registered on this host
source: JengoWork task 5698 (jengo-agi board 1), refinement 2026-10-17
type: pattern
date_integrated: 2026-10-17
tags: [engine-hooks, session-start, instincts, kaizen, claude-settings, e-drive, refinement, knowledge-clone]
relevance_to_jengo: anyone who "fixes" a hook path and then declares session injection working; anyone who writes to the shared knowledge clone from a hook
---

# Engine hooks 5698: a path fix alone injects nothing

Follow-up to `tool-tier-promotion-4007-...` (Trap 2). That note says instinct.py was fixed and the hooks are task 5698. Refinement of 5698 found four things the ticket did not say.

## 1. No hook is registered on this host
`~/.claude/settings.json` has no `hooks` key (only model/tui/theme), `settings.local.json` holds only permissions, jengo-agi never passes `--settings`/hooks, and no settings template in system-private references `session_start_hook`/`kaizen_hook`/`precompact_hook`/`cost_tracker_hook`/`wishmaster_hook`. `arr_mcp_server.py` is only mentioned in prose in `BOOTSTRAP.md`. The "prints nothing" symptom is real (reproduced: 0 bytes), but even after the paths are fixed a live session will not call the script. Check registration (`grep hooks ~/.claude/settings*.json`) before promising that a hook fix changes what a session sees. In this very session no `[Jengo SessionStart]` block was in context, which is the cheap live proof.

## 2. The path fix is small and verifiable on its own
Swapping `<jengo-root>/` for `<jengo-root>/` in a scratch copy of `session_start_hook.py` made it print `### Instincts`, the latest reflection and the OPEN_LOOPS head (6.7 KB). So the Done-when "prints the sections" is a pure path problem.

## 3. Not every file in the ticket's list is broken
- `tools/jengo-bootstrap.ps1` and `tools/verify-constitution.ps1` list E: only as the first of a candidate list and fall through to `<jengo-root>`. No change needed.
- `tools/autonomous-system-health-check.py` gets its root from `tools/resolve_jengo_path.py`, which reads `jengo-registry-machine/JENGO_PATHS.json` (that file also holds E: module paths). It has no caller and no scheduled task, and its other paths (`C:/scripts`, `C:/Users/<user>`) are dead too: delete, do not port.
- `precompact_hook` and `cost_tracker_hook` call `os.makedirs(dirname(target))`. With a root that does not exist they create the stray `<jengo-root>-knowledge-private` the 4007 note warns about. A shared resolver must return nothing for a missing root and writers must skip.

## 4. Writing hooks would land in a diverged, dirty clone
The local `<jengo-root>\jengo-knowledge-private` was ahead 635 / behind 1279 versus origin and had modified tracked files (instincts.jsonl, events). Sessions push knowledge from scratch clones, not from it. Its newest reflection entry was 2026-10-09 while origin had 2026-10-16. So the READ hook injects an 8-day-old reflection and the WRITE hooks (kaizen/precompact/cost) would add uncommitted files nobody pushes. That is why registering the Stop/PreCompact hooks was kept out of the 5698 spec and put to the owner as an A/B question (A paths only, B also register SessionStart).

## Also
The 4007 note says instinct.py is "fixed", but the lookup exists only on open PR <github-org>/jengo-system-private#23 (branch `feat/4007-tool-tier-promotion`); main still hard-codes E:. Verify with `git show origin/main:tools/instinct.py` before citing a predecessor's fix as shipped. 5698 therefore leaves instinct.py to #23 to avoid a conflict.

## Reuse
Before specifying a hook/MCP/path fix: (a) reproduce the symptom, (b) swap the path in a scratch copy to see if that alone fixes it, (c) check the registration point, (d) check what the write targets look like (dirty/diverged clone, `makedirs` of a missing root).
