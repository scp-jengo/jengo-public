---
name: jengo-agi-vue-setup-unreturned-binding-silent-undefined-3424
description: jengo-agi wwwroot/index.html is a monolithic no-build Vue 3 app - a template referencing a setup() const that was never added to the returned object silently evaluates to undefined (no ReferenceError, no dev warning caught by default error handling) instead of throwing at the point of the missing binding
metadata:
  type: project
---

Task 3424 ("black-screen crash when viewing a finished session's log") was refined with a
plausible-looking but WRONG diagnosis: a prior session traced the crash to the tool_result
branch's unguarded `e.text.length` and assumed a malformed log entry tripped it. Deep static
analysis of `parseJsonlLine()` proved that function can never produce an entry with
`text === undefined` for any real JSON shape (confirmed by also scanning all 2,729 real
production `.log` files — zero anomalies, including real `tool_reference`/`image`/`document`
tool_result content items). The real bug was one line away from where the diagnosis pointed:
`parsedLogEntries` (and `formatToolInput`) were declared with `const` inside `setup()` but
never added to the big object `setup()` returns — so `v-if="parsedLogEntries.length"`, the
gate around the *entire* parsed-conversation view, evaluated `undefined.length` on literally
every finished-session log open, no malformed entry required.

**Why:** jengo-agi's dashboard (`wwwroot/index.html`) is a single ~3,500-line file, one
`createApp({ setup(){...}; return {...} })` call, no build step, no SFCs, no lint pass that
would catch an unused/unreturned `const`. Vue 3's runtime template compiler resolves any
identifier not present on the render context via a `with(_ctx)` proxy whose `get` trap
returns `undefined` for unknown keys (a deliberate design choice — it also emits a dev-mode
console warning "Property was accessed during render but is not defined on instance", easy to
miss among other console noise). This means a forgotten return-object entry is NOT a build
error, NOT a ReferenceError, NOT even a loud runtime error — it's `undefined`, silently, until
something calls `.length`/`.foo` on it and throws a TypeError at the ACTUAL point of use, which
can be one `v-if` gate away from the real defect (the missing `return` line).

**How to apply:** when investigating a crash in this file (or any large no-build Vue 3 SFC-less
app) whose stack trace shows `Cannot read properties of undefined (reading 'X')` inside the
compiled render function, do not assume the crashing expression itself has a bad *value* —
first check whether every identifier in that expression is actually present in the `return {...}`
object at the end of `setup()`. `grep -n "^\s*<name>,\|<name>," ` against the return block is a
30-second check that would have found this instantly, versus the ~30 minutes spent proving
`parseJsonlLine()`'s output was already safe. This class of bug is systemic risk for this file
specifically (no compiler/linter safety net) — any future PR that adds a new `ref`/`computed`/
`const fn` used in the template must remember to add it to the return object, and a reviewer
checking such a PR should specifically verify every new template identifier appears there.

**Reusable verification technique** (used to both reproduce the bug and prove the fix, with
zero guessing): serve the candidate fix from a throwaway static file server on a spare port
(`python -m http.server <port>` in `wwwroot/`), then in Playwright route every `/api/*` and
`/jengo-agi/*` (SignalR hub) request through to the REAL running production instance
(`route.continue_(url=url.replace(':<sparePort>', ':<realPort>'))`) so auth/status/data are all
real — only intercept the ONE endpoint under test (here, `/api/agents/{fakeId}/log`, fulfilled
with a real `.log` file's content read from disk) and seed `localStorage` with a synthetic
finished-agent entry matching the app's own persisted-history shape (`jengo-agi-history-v3`).
This gets a fully faithful "real backend + candidate frontend" A/B test without touching the
live deployed file, and without needing a full local dev environment for the backend. See
[[headless-orchestration-no-browser-mcp-transient-playwright-install]] for the underlying
Python-playwright-without-an-MCP-tool setup this built on.
