---
title: Review check — new chat tool must inherit the codebase's own anonymous-caller data-redaction convention
source: task 869ebn5ad / PR #733 (a client Insights, Observations feature integration)
type: pattern
date_integrated: 2026-07-31
tags: [code-review, security, access-control, chat-tools, a client-platform, anonymous-endpoints]
relevance_to_jengo: sharpens the existing STATE-ENABLING CHECK review step with a concrete, cheap sub-test — grep the tool's own file-neighbors for an existing redaction convention before trusting that "the tests pass" means the tool is safe on an anonymous surface
---

# Review check: new chat tool must inherit the codebase's own anonymous-caller data-redaction convention

## Core Claims

1. A PR can be fully green (build clean, 100% new-test pass, real E2E walkthrough) and still ship an
   access-control regression, because the regression lives in a codebase-wide *convention* the new
   code silently didn't follow — not in anything the new code's own tests exercise.
2. When a new tool/handler is added to an already-anonymous-reachable execution surface (a chat tool
   registry invoked from an `[AllowAnonymous]` endpoint), the review question is not "does this PR's
   own diff look safe" but "does this PR's new code apply the SAME data-gating convention its
   immediate neighbors in the same file/registry already apply."
3. The cheapest, most reliable way to find that convention is to grep the tool interface's OTHER
   implementations in the same registry for the auth/role parameter the new code also received but
   didn't use.

## Key Concepts

- **Anonymous-by-design controller**: a controller where anonymous access is the *default* stance on nearly every action is a strong signal the whole surface is genuinely public-facing, not an oversight, so anything reachable through it must assume a fully anonymous caller.
- **`user`-threaded chat tool**: this codebase's `IChatTool.ExecuteAsync(Guid entryId, string
  parametersJson, ClaimsPrincipal? user)` signature exists specifically so a tool can self-gate
  sensitive output per caller — the registry's own XML doc comment says so explicitly
  (`ChatToolRegistry.ExecuteToolAsync`, "so it can gate sensitive data ... the same pattern used for
  the initial chat-context price redaction").
- **Shared redaction helper**: an established, reusable helper that strips a sensitive field for any caller who is not in a privileged role, including a `null`/anonymous principal. Sibling tools in the same registry already call it.

## Key Relations

- New chat tool accepts `ClaimsPrincipal? user` in its signature (interface-mandated) BUT never reads
  it → tool is blind to caller privilege → tool returns the same payload to Admin and to an anonymous
  internet visitor.
- The direct REST controller for the same data already encodes the intended privilege boundary (admin-only reads) -> that boundary is the ground truth the new tool needs to reproduce, not re-derive from scratch.
- A controller that is `[AllowAnonymous]` almost everywhere else in the same file → any new capability
  wired into it inherits "fully public" by default unless it explicitly re-asserts a narrower scope.

## Architecture / Mechanism

Concretely, in the reviewed PR:
- A public (anonymous) chat endpoint dispatches model tool calls through a shared tool registry to individual tool implementations, passing the caller's principal down the chain.
- The new tools received the principal but never consulted it, unlike their file-neighbor, which applies the shared redaction helper.
- Net effect: any anonymous chat message could retrieve a curator-only queue that the equivalent REST controller restricts to admins, and that the one deliberately public endpoint limits to already-approved rows. The review sent it back with the sibling's gating pattern cited as the fix.

## Implications for Jengo

- Add this as a concrete sub-check under the existing **STATE-ENABLING CHECK** in the review protocol
  (`AgentCoordinator.cs` `BuildReviewTaskPrompt`): when a diff adds a new handler to an existing
  tool-registry/plugin pattern (chat tools, agent tools, webhook handlers — anything invoked
  generically by name from a shared dispatcher), grep that registry's OTHER implementations for the
  auth/role parameter the new handler also receives. If a sibling uses it to gate output and the new
  handler doesn't, that's a real, specific, actionable finding — not speculative.
- This is cheap to run (one grep + read 2-3 sibling files) and catches exactly the class of bug that
  100% green tests cannot catch, because the new tool's own tests were written by the same session
  that missed the gating requirement — they test "does it record/find the right rows," not "does it
  leak curator-only rows to an unauthenticated caller."
- General principle beyond this one repo: **a new plugin/handler is only as safe as the LEAST safe
  caller reachable through its dispatcher, not the caller the implementer had in mind while writing
  it.** Whenever a registry pattern is anonymous-reachable anywhere in its call chain, review it
  against that anonymous case explicitly, don't infer safety from "it's for the internal agent."

## Connections to Existing Knowledge

- Extends the STATE-ENABLING CHECK pattern already embedded in the review protocol
  (`knowledge/review-new-state-exposes-latent-untouched-code-path.md`, task 869e9a954 / PR #19,
  simple-translation-manager) — that case was about a *state* (inactive language) becoming reachable
  through code the diff never touched; this case is about a *caller privilege level* (anonymous) being
  reachable through code (the public controller) the diff never touched, but exploiting NEW code
  (`SearchObservationsTool`) the diff DID add. Same shape, different axis (state vs. caller).
- Connects to `knowledge/review-backend-flag-unconsumed-by-frontend-ui-fix-incomplete.md`'s general
  lesson that a PR's own stated purpose ("wire agents into Observations & Evidence") can be fulfilled
  at the mechanical level while missing an implicit non-functional requirement (here: privilege
  parity with the REST API covering the same data) that no acceptance-criteria checklist named
  explicitly.

## Actionable Takeaways

- When reviewing any PR that adds a handler to a shared dispatcher (chat tools, agent tools, plugin
  registries), before approving: identify the dispatcher's most permissive real-world caller (grep the
  controller chain for `[AllowAnonymous]` / lowest-privilege role reachable), then check whether the
  new handler's neighbors already have a redaction/gating convention for that caller — and whether the
  new handler follows it.
- Cite the in-file precedent directly in the review comment (exact file:line of the sibling that does
  it right) — this makes the fix mechanical for the implementer rather than a fresh design question.
