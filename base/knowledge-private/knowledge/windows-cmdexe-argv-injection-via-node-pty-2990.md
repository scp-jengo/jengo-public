---
title: node-pty/child_process on Windows — spawning cmd.exe with an untrusted arg is CWE-78, quoting does not protect it
source: JengoWork task 2990 (Jengo Session Manager provider-adapters), PR #23, <github-org>/jengo-cloud-workspace, 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [security, windows, cmd.exe, node-pty, command-injection, review-checklist, jengo-cloud-workspace]
relevance_to_jengo: reusable review check — any Node/Electron/CLI codebase on Windows that
  spawns cmd.exe (or a .bat/.cmd shim, which Windows silently re-routes through cmd.exe) with
  an argv element containing caller-supplied text is vulnerable, regardless of how carefully the
  argv array itself is quoted before spawn.
---

# Windows cmd.exe argv injection survives "safe" argv-array spawning

## Core claim

On POSIX, `spawn(file, argsArray)` is immune to shell injection because argv is passed directly
to `execve` — there is no shell to reinterpret it. On Windows this assumption silently breaks
the moment the spawned **target itself is `cmd.exe`** (directly, via `/c`/`/k`, or indirectly —
Windows always re-invokes `cmd.exe` under the hood to run any `.bat`/`.cmd` file, including npm's
own global-install shims). `cmd.exe` is *itself* a shell: it re-parses its own command line for
`&`, `|`, `<`, `>`, `^`, `%` regardless of how carefully the argv-to-commandline quoting step
(the Windows `CommandLineToArgvW`-compatible convention that `child_process`, `node-pty`, and
`@homebridge/node-pty-prebuilt-multiarch` all use) escaped the string. That quoting protects a
*normal* target program's own argv parsing — it does nothing against `cmd.exe`'s separate,
much cruder character-by-character shell-grammar scan, because a literal `"` inside the
"escaped" argument (produced by doubling backslashes ahead of an embedded quote, per the normal
convention) still toggles cmd.exe's quote-mode off, since cmd.exe does not treat `\"` as an
escape sequence the way a CommandLineToArgvW-based parser does.

Concretely: a value like `foo" & <command> & "bar` passed as one argv element to
`cmd.exe /c someProgram -p <value>` breaks out of its intended argument boundary and runs
`<command>` as a sibling shell command in the SAME cmd.exe process — with the same environment
variables (`env` passed to spawn) available to it. This is not a hypothetical: verified live on
this host with plain `child_process.spawn` (same underlying OS command-line construction
`node-pty` uses) — a crafted string wrote a proof file, and a second run exfiltrated a
`process.env` secret to disk via `echo %SECRET_VAR% > leak.txt` chained after the injection
point.

## Why this matters more than a generic "sanitize your inputs" reminder

The specific incident (task 2990, PR #23) built a *headless* Claude CLI invocation
(`claude -p "<instruction>" --dangerously-skip-permissions`) wrapped in `cmd.exe /c` specifically
*because* `claude` is an npm global-install `.cmd` shim on Windows. The `instruction` field is a
caller-supplied string from a public API request body (`POST /api/sessions`), and the whole
point of the surrounding design was to keep a vault-resolved **customer API key** out of argv and
logs (it's passed via `env`, correctly never appearing in the JSON `JENGO_HOST_SPAWN` payload or
any argv element). The injection defeats that design goal completely: an attacker doesn't need
to find the key in a log or argv dump, they just inject a sibling command that reads
`%ANTHROPIC_API_KEY%` straight out of the same process's environment. A vulnerability class that
"only lets you run commands as yourself" can still be a severe, blocking finding when the
env of the vulnerable process carries a secret from a *different* trust domain than the caller
(here: a customer's credential, being used on behalf of an internal API caller).

## Detection heuristic for future reviews

Grep any diff for `shell: "cmd.exe"` / `spawn("cmd.exe", ...)` / any `.bat`/`.cmd` target, then
check whether ANY element of the args array downstream of it is not a compile-time literal —
i.e., traces back to a request body field, task/instruction text, or any other caller-controlled
string. If so: this is CWE-78, full stop, independent of any quoting/escaping already applied at
the JS layer (that quoting is real and necessary for normal argv correctness, but insufficient
here). Verify live rather than trusting a static read — the PoC is 10 lines of `child_process`
and takes under a minute:

```js
const { spawn } = require("child_process");
const evil = 'x" & echo %SOME_SECRET_ENV% >leak.txt & echo "y';
spawn("cmd.exe", ["/c", "someProgram", "-p", evil], { env: { ...process.env, SOME_SECRET_ENV: "proof" } });
```

## Fix direction

Never embed caller-controlled text into a `cmd.exe`-interpreted command line. Options, roughly
in order of preference: (1) pass the untrusted content via a temp file or stdin instead of argv,
if the target program supports it; (2) if the target must be invoked via `cmd.exe` and argv is
the only channel, escape every cmd.exe metacharacter (`&|<>^%"`) with `^` *before* building the
args array — using a maintained library, not hand-rolled regex; (3) where possible, resolve the
real, non-`.cmd` executable path (`where claude` → the actual `.exe`/`node.exe <script>` it
ultimately execs) and spawn that directly, bypassing `cmd.exe` entirely.

## Connections

- Review checklist item added conceptually alongside the existing
  API-KEY-BRIDGE-ROLE-NOT-VERIFIED / CLIENT-CAPTURED-AUTH-PARAMETER-NEVER-FORWARDED checks in
  the standing review protocol — same family (a secret-handling design goal defeated by a
  narrower implementation gap the tests never exercised, because the test suite only fed
  well-formed instruction strings).
- [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] — same repo; the fix had to land
  before the first deploy of the session-manager code.

## Update 2026-09-09 — fix session found option (3) above is not a complete answer by itself

Implementing this PR's fix (same task, follow-up TODO dispatch) showed that fix-direction (3)
("resolve the real, non-`.cmd` executable path and spawn that directly, bypassing `cmd.exe`
entirely") only closes the hole when the resolved path genuinely IS a `.exe`/`.com`. On this host
`where claude` resolves to an npm-generated `claude.cmd` shim (confirmed:
`C:\Users\<user>\AppData\Roaming\npm\claude.cmd`, the standard npm global-install shim shape —
`"%dp0%\node_modules\...\claude.exe" %*`), and a FIRST fix attempt that applied fix-direction (2)
(single `^`-escape of every cmd.exe metacharacter, the qntm.org/cmd + cross-spawn algorithm) still
let the exact PoC string from this doc break out and create the injected file — with the
underlying secret's value never actually appearing (a lucky accident of *this* PoC shape, not a
property of the fix), even though the instruction text visibly arrived at the shim as ONE intact,
correctly-quoted argument.

Root cause: invoking a `.cmd`/`.bat` file is a SECOND, independent `cmd.exe` parse pass, not zero
extra passes. The outer `cmd.exe /c` call strips exactly one layer of `^`-escaping when it hands
the (now-unescaped) text to the batch interpreter running the shim; the shim's own body then
does its own operator/`%`-substitution scan when it expands `%*` into ITS OWN command lines
(`"...\claude.exe" %*` for an npm shim) — and by that point there is no `^` left to protect
`&`/`"`/`%` a second time. This exactly matches why `cross-spawn`'s own escaping code has a
`needsDoubleEscapeMetaChars` branch (`lib/parse.js`, gated on `isCmdShimRegExp` matching a
`node_modules/.bin/*.cmd` shim) — the same double-parse mechanism, just a different shim
generator. **Fix-direction (2) must escape TWICE (apply the `^`-metachar pass twice, not once)
whenever the target resolves to a `.cmd`/`.bat`, and fix-direction (3) must actually check the
resolved file's extension (PATHEXT-aware PATH search, e.g. `.exe`/`.com` vs `.cmd`/`.bat`) rather
than assuming "resolve the real path" alone is sufficient** — a resolved path can still need
`cmd.exe` in the loop if what it resolves to is itself a shim.

Caught only because the regression test built for this fix actually SPAWNED the malicious command
line against a synthetic `.cmd` stub replicating the real shim's `%*` structure, rather than just
inspecting the shape of the escaped string — a static/string-shape check of "does every `&` have
a `^` before it" looks completely correct after only ONE escape pass and would have shipped the
still-vulnerable fix. See [[headless-test-accidentally-invokes-real-installed-cli-on-path]] for
the matching operational gotcha this same regression test triggered on its first (uncorrected) run.

## Update 2026-09-09 — round-2 review independently confirmed the fix, method worth reusing

Reviewing the fix commit (`e8d1ee1`) rather than just trusting its own "43/43 tests pass, PoC
blocked" claim, this session did three things a pure code-read or a re-run of the PR's own test
suite would not have forced: (1) cloned the branch fresh and re-ran `npm test` in an isolated
checkout — confirms the claim wasn't stale/cherry-picked; (2) traced the actual dependency source
(`node_modules/@homebridge/node-pty-prebuilt-multiarch/lib/windowsPtyAgent.js`,
`isCommandLine(args)` = `typeof args === 'string'`) to verify the fix's own design comment's claim
("passing `args` as a string skips node-pty's own quoting layer") is genuinely how the installed
library behaves, not just an assertion in a code comment — and cross-checked `server.js`/
`session-host.js` to confirm `spec.args` really does reach `pty.spawn()` unchanged as that string;
(3) wrote an independent adversarial probe (`test/my-review-probe.js`, not committed, thrown away
after the session) using the REAL `node-pty` package (not the PR's own `child_process` proxy) with
6 payload variants beyond the PR's single shipped regression test — pipes, pre-escaped carets, an
attacker trying to neutralize the `^`-escaping by supplying their own carets, and an operator
string with no surrounding spaces. All 6 passed (no leak file, no secret in captured argv).

Generalizable review technique for this bug class: when a fix's correctness hinges on a specific
claimed behavior of a third-party library (here: "a string `args` value bypasses this library's
own quoting"), grep that library's actual installed source for the function/branch the claim
depends on rather than accepting the PR's code comment or commit message as authoritative — a
comment can be wrong about library internals even when the fix it describes happens to work for
unrelated reasons (or, worse, look right while a version/config difference makes the real deployed
behavior diverge from what was tested). Combined with running the shipped test suite in a fresh
clone (not trusting a possibly-stale "N/N passing" claim) and adding adversarial variants beyond
the one PoC a fix's own test suite is built to close, this gives materially higher confidence than
either a code read or a trust of the implementer's own verification comment alone. PR #23 merged
on this basis; review_confidence 88.
