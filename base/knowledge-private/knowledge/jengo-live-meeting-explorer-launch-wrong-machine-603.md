---
title: jengo-live-meeting "open folder in Explorer" fails — server-side GUI-launch can never work
source: JengoWork task 603 refinement, live meeting 2026-08-10
type: discovery
date_integrated: 2026-08-22
tags: [jengo-live-meeting, run_command, wrong-machine, explorer.exe, tool-calling, refinement]
relevance_to_jengo: Jengo's own live-meeting voice assistant has a generic run_command tool with
  no gating — a request that "sounds achievable" (open a folder) can hit a structural wall the
  model has no way to detect on its own, because the failure looks like an ordinary shell error.
---

# jengo-live-meeting "open folder in Explorer" fails — server-side GUI-launch can never work

## Core Claims

1. `jengo-live-meeting` (github.com/<github-org>/jengo-live-meeting, `server.js`) is a Node/Express
   voice assistant joined into live video meetings, with an OpenAI function-calling tool set
   (`JENGO_TOOLS`, ~line 752-764) including a fully generic `run_command` escape hatch — there is
   no dedicated "show location"/"open folder"/"reveal in Explorer" tool.
2. When asked to show a storage location, the model free-forms a shell command (e.g.
   `explorer.exe "<path>"`) through `run_command`, executed via `execAndFormat` (~line 531-549,
   a promisified `child_process.exec`).
3. The Node process runs on the shared Maendeleo the dev server, not on the meeting
   participant's own PC. A GUI window `explorer.exe` opens there is on the server's own invisible
   desktop session — useless to the user regardless of whether the command "succeeds."
4. Compounding bug: `explorer.exe` commonly exits non-zero even on ordinary success.
   `execAndFormat`'s exec-promisify treats any non-zero exit as a failure and reports it back to
   the model/user as an error — so even a hypothetically-successful server-side launch would still
   surface as "Jengo reported an error."
5. A code comment at line 528 (`// Path restrictions: geen (the owner's eigen machine — volledige
   toegang)`) reflects a design assumption — this runs on the owner's own machine — that the actual
   deployment topology contradicts. `isAllowedPath()` right below it is a dead stub (defined,
   never called) — not an actual security gate, a separate finding worth flagging if this tool
   set is ever hardened.

## Key Concepts

- **Server-side GUI-launch fallacy**: a Node/child_process tool call to open a native OS window
  (Explorer, a file dialog, any desktop app) only ever affects the machine the Node process is
  physically running on. When that process is a shared server the user connects to over a browser
  tab, no exit code, working path, or error-handling fix can make the launch visible to the user
  — the fix has to be architectural (answer with text/a link instead), not a path/exit-code
  correction.
- **Exit-code-as-error blind spot**: wrapping `exec`/`execFile` in `promisify` treats ANY non-zero
  exit as a thrown error. Several common Windows GUI launchers (`explorer.exe` chief among them)
  routinely return non-zero on success, so this pattern generates false "error" reports even in
  the (here, moot) case where the command did what was asked.

## Architecture / Mechanism

`run_command` case (~line 670-692) wraps whatever shell string the model composes in
`powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -Command "<command>"` and executes
it via `execAndFormat`. There is no allow-list, no distinction between "informational" commands
(read a file, list a directory) and "GUI/OS-interaction" commands (open Explorer, launch an app),
and no confirmation gate at all — `docs/mode-and-task-integration-plan.md` in the same repo
already documents this gap independently (from a task-364 architecture audit), proposing a
confirmation gate that was never implemented for `run_command`.

## Implications for Jengo

- Recommended fix (written into JengoWork task 603's refined spec, not yet implemented): guard
  `run_command` — or the system prompt (~line 736-749, which explicitly instructs the model
  "Voer taken concreet uit via tools — beschrijf niet wat je gaat doen maar DOE het") — against
  OS GUI-reveal launchers, and let the model answer "show me the location" using the path it
  already has from `list_directory`/`read_file`, as plain text.
- A genuine client-side "reveal in Explorer" (running on the user's own machine, not the server)
  is a separate, much larger feature — would need a local companion helper or a browser-side
  affordance — and is out of scope for this fix.
- Broader takeaway for any future agent-tool design: before adding a tool/system-prompt
  instruction that lets an LLM "just do it" via shell-out, check whether the action's *effect*
  (a GUI window, a local file write, a notification) is scoped to the process's own host or to
  the end user's device. If they differ, no amount of command-string correction closes the gap.

## Connections to Existing Knowledge

- Same root-cause family as `logs/reflection.log-20260822.md` (line 253) — a WhatsApp-inbox
  bug in jengo-agi from a hardcoded local-drive assumption (`E:\`) that doesn't exist on the
  actual deployment machine. Both are instances of "code written assuming it runs where a human
  is sitting, deployed instead to a shared server."
- `jengo-meetingassistant` (deployed as `C:\jengo-meeting`, source on a different machine,
  `E:\projects\meetingassistant`) is an older sibling app with no tool-calling capability at all
  — confirms the command-execution surface is new/specific to `jengo-live-meeting`, not a
  long-standing shared risk across both meeting bots.
- `docs/mode-and-task-integration-plan.md` (jengo-live-meeting repo) — pre-existing internal
  audit already flagging `run_command`/`JENGO_TOOLS` as ungated, unconfirmed.

## Actionable Takeaways

- When refining or implementing any "Jengo should do X on my computer" ticket sourced from a
  live-meeting transcript, check FIRST whether the assistant handling that meeting runs
  server-side (jengo-live-meeting, on Maendeleo) before assuming a local-machine fix is even
  possible — many "it didn't work" reports in this class are structurally unfixable as literal
  requests and need a text/link answer instead.
- When auditing any `child_process.exec`-based tool wrapper, check whether it treats non-zero
  exit as failure unconditionally — this hides real successes and manufactures false error
  reports for known-quirky launchers (`explorer.exe`, `start`, some CLI tools with non-standard
  exit conventions).

## Update — Implementation Shipped (2026-08-25)

The recommended fix above landed in `jengo-live-meeting` PR #6 (task 603 implementation
session): a new pure, unit-tested `lib/command-guard.js` (`isGuiRevealCommand()`) intercepts
`explorer`/`explorer.exe`, cmd `start` (unless `/b`), `Invoke-Item`, and `Start-Process
explorer` — checked per `&&`/`;`/`|`-separated command segment — BEFORE `run_command` reaches
`execAndFormat`, returning a message telling the model to answer with the path via
`list_directory`/`read_file` instead. The system prompt (~line 746-750) now also explicitly
instructs this. `isAllowedPath()`'s dead-stub status (finding #5 above) was left as-is — out of
scope for this fix, still worth flagging separately if `run_command` is ever hardened further.

This turned out to be a structural risk class, not a one-repo bug: any Jengo instance with a
generic shell/command tool on a host the asking human isn't physically at (this includes this
orchestration session's own Bash/PowerShell tool access) carries the same latent risk.
Formalized as Rule 28 in `jengo-system-private/rules/zero-tolerance.md`. jengo-agi's own
orchestration tool surface was checked and has no equivalent guard yet — flagged as an open
follow-up, not fixed in this session (out of scope for the jengo-live-meeting task). See
`knowledge/gui-reveal-command-invisible-on-shared-server-603.md` for the cross-system framing.
