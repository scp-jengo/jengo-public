---
title: jengo-agi dashboard has no global Vue error handler - one bad reactive entry blanks the whole page forever
source: JengoWork task 3424 refinement session, 2026-09-14
type: pattern
date_integrated: 2026-09-14
tags: [jengo-agi, vue, frontend, error-handling, debugging]
relevance_to_jengo: jengo-agi's own dashboard is a tool Jengo/the owner depend on to inspect agent runs; a crash class here silently defeats Jengo's own observability of itself.
---

# jengo-agi dashboard: no global Vue error handler, single bad entry blanks page forever

## Core Claims
1. `wwwroot/index.html` (jengo-agi's whole frontend is one inline Vue 3 app) has zero
   `app.config.errorHandler` / `onErrorCaptured` anywhere (confirmed via
   `grep -n errorHandler wwwroot/index.html` returning nothing).
2. Vue 3's single root render function re-evaluates the ENTIRE template on every reactive
   change, not just the section that changed. If any expression in the template throws
   (e.g. reading a property off `undefined`), the render exception fires on every future
   trigger too - not just the one that first caused it.
3. When the bad data lives in a persistent `ref` (not a one-off local variable), the crash
   becomes permanent for the rest of the page's lifetime: every unrelated poll tick,
   status refresh, or other UI update re-triggers the same render exception, because the
   ref still holds the bad value.
4. From the user's perspective this looks like "the whole app went blank/black" - not "one
   modal glitched" - because nothing ever recovers without a page reload.

## Key Concepts
- **Render-tree-wide blast radius**: a single-file-template Vue app (no route-level code
  splitting, no per-component error boundaries) means ANY unguarded expression anywhere in
  the template is a whole-app crash risk, not a locally contained one.
- **Persistent bad state**: a crash is "self-healing" (clears on the next unrelated render)
  only if the offending value was transient. A crash caused by a value sitting in a `ref`
  that nothing subsequently clears is NOT self-healing - it repeats indefinitely.

## Architecture / Mechanism
Confirmed concretely on task 3424: clicking "view log" for a finished session
(`viewLog(a)`) sets `showLog.value = true`, which brings the Log Viewer modal's template
into the render tree for the first time. If `parsedLogEntries` (a `ref([])` populated from
parsing a `.jsonl` log file) contains an entry whose shape the template doesn't fully
guard against (the modal's `tool_result` branch reads `e.text.length` with no fallback),
the very first render of the modal throws. Because `parsedLogEntries` isn't cleared until
the NEXT `viewLog`/`viewLiveConsole` call, and the modal (`showLog`) is never able to close
(the click to close it also triggers a render, which also throws), every subsequent
reactive trigger (an agent-poll `tick()`, `loadAutonomous()`, etc. - all unrelated to logs)
re-hits the same crash. Confirmed via the browser's own stack trace: `viewLog`, `tick`, and
`loadAutonomous` all appear as separate top-level frames leading into the identical
`TypeError: Cannot read properties of undefined (reading 'length')` inside the same
compiled render function.

## Implications for Jengo
- Any future jengo-agi frontend bug report describing "the whole page went black/blank"
  after some specific click is very likely this exact mechanism: find what `ref` that
  click populates, and grep the template for an unguarded property/array access on a
  per-item field fed by that ref (especially `.length`, `.slice`, `.map` with no `?.`,
  `||`, or a truthy prefix check).
- The permanent-repeat signature (same error, multiple unrelated call-site frames, e.g.
  `tick`/`loadAutonomous`/a click handler all appearing across repeated identical stack
  traces) is itself diagnostic: it tells you the bad value is sitting in a persistent
  `ref`, not a one-off computation - so the fix must also address why the ref never clears
  (closing the modal should reset the offending ref), not just guard the read.
- This whole crash CLASS could be eliminated at the root with a single `app.config
  .errorHandler` (or per-modal `onErrorCaptured`) added once to this file - worth
  proposing as its own follow-up hardening task rather than re-discovering "no error
  handler exists" every time a new unguarded-field bug surfaces here.

## Connections to Existing Knowledge
- Sibling to the many jengo-agi isolated-harness verification patterns already in
  `jengo-system-private/CLAUDE.md` (search "jengo-agi itself is a special case") - the
  same file documents how to headlessly verify jengo-agi backend changes without booting
  the live orchestrator; this note is the frontend-debugging counterpart.
- Relevant prior art: PR #194 ("readable conversation view in agent log modal (parse
  JSONL)") introduced the `parsedLogEntries`/`tool_result` code path this bug lives in.

## Actionable Takeaways
- When implementing task 3424's fix: guard the specific `e.text.length` read AND add the
  global error handler, not just the one-line patch - the patch alone leaves the whole
  crash class open for the next unguarded field.
- When diagnosing ANY "jengo-agi dashboard went blank" report going forward: check for a
  global error handler FIRST (grep `errorHandler`) before assuming the fix requires deep
  root-cause work on the specific triggering data - the absence of a handler is *why* a
  local bug becomes a whole-page incident, and is worth fixing independently of whatever
  specific field caused this particular occurrence.
