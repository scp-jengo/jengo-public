---
title: A regression test that spawns a real shell command can accidentally invoke a real, live CLI tool already installed on this orchestration host's PATH
source: JengoWork task 2990 (Jengo Session Manager provider-adapters), PR #23, <github-org>/jengo-cloud-workspace, 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [testing, security, windows, path, claude-code, playwright-adjacent, review-checklist, jengo-cloud-workspace]
relevance_to_jengo: this orchestration host has `claude`, `codex`, and other real CLI tools
  genuinely installed and authenticated on PATH — any test that constructs a real shell/spawn
  command line for verification purposes (not just unit-testing a pure function) risks calling
  one of them for real.
---

# A test spawning a real command line can accidentally run this host's own live `claude` CLI

## Core claim

This machine is a live Claude Code orchestration host: `claude` is a genuinely installed,
authenticated, real npm global CLI on PATH (`where claude` → an npm `claude.cmd` shim wrapping
`claude.exe`), not a stub or a name that merely happens to collide with test fixture text. Any
regression test that builds a real `spawn()`/`cp.spawnSync()` command line to verify Windows
shell-escaping behavior (e.g. proving a `cmd.exe` injection fix actually works, per
[[windows-cmdexe-argv-injection-via-node-pty-2990]]) and does not explicitly isolate `PATH`
before running it will resolve `claude` to the REAL CLI and actually invoke it — starting a
real, live, `--dangerously-skip-permissions` agent session against whatever garbage/PoC prompt
text the test constructed, consuming real API budget and taking real (if harmless-looking)
actions in the test's scratch working directory.

This happened on the first (working, not yet isolated) version of the regression test for the
cmd.exe-injection fix on this exact task: the test built the reviewer's malicious PoC string as
a headless-Claude `instruction`, spawned the resulting `cmd.exe` command line with no PATH
override, and the assertion failed with `leak.txt bestaat` — but the failure evidence in
`result.stdout` was literally `"Hello! How can I help you today? ... It looks like your message
may have gotten cut off."`, a genuine conversational reply from a real Claude Code session that
had just run, unattended, with `--dangerously-skip-permissions`, and had used its own file-write
tool to create the "leaked" file (writing the LITERAL, unexpanded string `%JENGO_TEST_SECRET%`
into it — proving the cmd.exe-level injection itself was NOT what created the file; a live
agent's own tool use was).

## Why this is a distinct hazard from the vulnerability the test exists to catch

It is easy to read "leak file exists → assertion correctly caught a real vulnerability" and move
on to patching the escaping — but the leaked file's *content* is the tell: an unexploited
cmd.exe injection would write the literal secret value (`topsecret-marker`), because
`%JENGO_TEST_SECRET%` is cmd.exe's own env-var syntax and a successful shell-level escape would
expand it before the write. Literal, unexpanded `%JENGO_TEST_SECRET%` text in the output file
means NO shell-level expansion happened at all — the file was created by something that
treated the whole malicious string as inert prose and chose, on its own initiative, to write a
piece of it to disk. That "something" was a real, live LLM agent process, not a shell operator
chain. Conflating the two (assuming any file creation proves the shell-escaping is still broken)
would have led to over-fixing a problem that didn't exist at the shell layer while missing that
the test itself was unsafe to run as written.

## Fix / standing rule for any future test in this class

Before writing a test that constructs a real command line naming any provider CLI this host has
installed (`claude`, `codex`, or similar), isolate `PATH` for the duration of the spawn so the
named command resolves to a local, synthetic stub instead of the real tool:

```js
function withStubOnPath(binDir, fn) {
  const originalPath = process.env.PATH;
  process.env.PATH = `${binDir}${path.delimiter}${originalPath}`;
  try { return fn(); } finally { process.env.PATH = originalPath; }
}
```

Write the stub to faithfully replicate the REAL tool's actual resolution shape when that shape
is itself part of what's under test (here: a `.cmd` npm shim using `%*`, not a raw `.exe`) —
a stub that's simpler than the real target can hide the exact defect (the double-`cmd.exe`-parse
bug in the linked doc) the test was trying to catch. Assert on artifacts the stub itself writes
(e.g. a captured-argv file), never on the live tool's own behavior.

More generally: before running ANY test that spawns a real process by a bare command name
(not an absolute path) on this host, ask "is this name also a real, installed, authenticated
CLI I have access to?" `claude` and `codex` are the two most likely collisions given this
host's role, but the same risk applies to any future test naming `git`, `gh`, `npm`, `python`,
etc. combined with attacker-controlled-looking argument text — those are far less dangerous to
invoke for real (no live agent session, no API spend) but can still have real side effects
(writing files, network calls) that a test should not trigger unintentionally.

## Connections

- [[windows-cmdexe-argv-injection-via-node-pty-2990]] — the vulnerability/fix this test exists
  to verify; its "Update 2026-09-09" section covers the double-escape-for-.cmd-shims fix this
  same test caught being incomplete on its first pass.
- `jengo-knowledge-private/knowledge/headless-orchestration-no-browser-mcp-transient-playwright-install.md`
  and the sibling headless-verification patterns in `jengo-system-private/CLAUDE.md` — same
  general family of "verify with a real, minimal harness rather than a mock", but this is the
  cautionary counterpart: minimal-harness verification can go too far and touch a REAL external
  system that happens to be reachable, when the intent was only ever to exercise local
  shell-escaping logic.
