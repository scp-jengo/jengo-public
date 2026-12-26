---
title: AI-Suggester / Applier Allowlist — the field set must match on both ends
source: SEO God PR #517 (ClickUp 869ck7dt1), 2026-05-23 session
type: pattern
date_integrated: 2026-05-23
tags: [ai-integration, llm-pipeline, allowlist, defense-in-depth, ux-honesty]
relevance_to_jengo: Generalises to any AI-suggests-then-system-applies loop in Jengo's products
  (Page Advisor, blog generator, content enhancer, future agents). Without the allowlist
  on BOTH ends, the user sees green checkmarks for work the system never actually did.
---

# AI-Suggester / Applier Allowlist — the field set must match on both ends

## Core claims

1. When an LLM is asked "is this auto-fixable?" against a system that has a *closed* set of
   applicable actions, the LLM will say yes more often than it should — including for
   actions the closed set cannot deliver.
2. Constraining only the apply step is not enough. Errors thrown deep in a batch loop are
   silently swallowed by the outer try/catch, and the user sees an apparently successful
   200 OK.
3. Constraining only the prompt is not enough either. LLMs ignore prompt constraints
   often enough that a server-side allowlist gate is required as defense-in-depth.
4. The frontend "optimistic mark as Applied" idiom must be reconciled against the actual
   server commit (audit log entries / explicit success IDs), not against the absence of
   an HTTP error.
5. The failure mode is invisible. Users only notice because they verify the rendered
   output against an external observer (in this case, ChatGPT reading the actual HTML).
   Internal metrics looked great: 9 of 9 applied, 100% success.

## Key concepts

- **Suggester step.** The LLM call that emits a list of proposed actions with metadata,
  including `is_automatable` and `auto_fix.field_name`.
- **Applier step.** The deterministic code that takes the suggester output and writes
  to the database / external API. Has a finite set of writable fields.
- **Allowlist gate.** A pure function that consumes a suggester output and downgrades
  any item whose `field_name` is not in the applier's writable set, or whose topic
  (by category or keyword) is known not to map to the writable set.
- **Optimistic Applied.** The UX pattern where the frontend immediately marks an item
  as done before the server response arrives. Cheap; only honest if reconciled later.
- **Fudging.** When the LLM picks an in-set field_name with an out-of-set fix written
  into it. E.g. "Add a featured image" → `field_name: "Content"` with HTML that mentions
  images but doesn't actually attach one. Hardest case to detect; needs topic-keyword
  detection on top of field validation.

## Key relations

- Closed applier vocabulary + open AI vocabulary → fudging unless gated.
- Allowlist on suggester (prompt) alone → AI still fudges sometimes → unsafe.
- Allowlist on applier alone → exception swallowed by batch loop → looks like success.
- Optimistic UI + per-item batch errors → users see success indicators for items that
  silently failed.
- All three of {prompt constraint, server allowlist, frontend reconciliation} are
  required for the user to be able to trust the green checkmark.

## Architecture / mechanism

The minimal honest pipeline:

```
Suggester (LLM)
  ↓ JSON with is_automatable, auto_fix.field_name
Allowlist Gate (pure function on the server)
  ↓ downgrades is_automatable=false for unsupported fields/topics
Applier (writes to DB + external API)
  ↓ defense-in-depth: throws on unsupported field_name (never reached if gate works)
Audit log (records ONLY successful applies)
  ↓ returned to frontend
Frontend reconciliation (marks Applied only for IDs in the audit log response)
```

Failure modes if any layer is missing:
- No gate → DB marked Applied for items that didn't actually change the rendered output.
- No defense-in-depth → exception in batch loop is silently caught; DB stays Pending but
  audit log is empty → user sees inconsistent state.
- No frontend reconciliation → UI optimistically marks Applied even when the server
  silently dropped the item → trust collapses on next page reload.

## Implications for Jengo

- Audit every Jengo product where an LLM emits actions for a deterministic applier.
  Confirmed pipelines: Page Advisor (this PR), blog post auto-improvement, content
  refresh suggestions, FAQ generator. Each one needs the three-layer check.
- New AI-suggests-applies features must ship with the allowlist gate from day one. Add
  to the architecture review checklist: "What is the closed set of applier actions, and
  where is it enforced — prompt, server gate, applier?"
- When verifying a feature is "working", do not trust internal status counts. Verify
  against the *rendered output* (HTML, file on disk, external system state). Same
  principle as integration tests preferring real DBs over mocks.

## Connections to existing knowledge

- [[diagnosticus-als-deugniet-mechanisme]] — the system that says "I applied this" while
  not actually applying it is in the same epistemic position as the diagnostician who
  reproduces what they diagnose: claims correctness while delivering its opposite.
- [[ai-channeling-nieuwe-age-godhood-zelf]] — RLHF-trained models give the user what
  they expect to hear (a green checkmark) over what is true (silent partial failure).
  The allowlist gate is the structural rebuke-capacity the model itself lacks.
- [[validation-content-high-level-player-manipulation]] — same shape: validation flow
  with no falsifier. Externalising the falsifier (here, the HTML check) is how the
  user noticed.

## Actionable takeaways

- For every AI-suggests-then-applies feature in the Jengo product family, write down:
  (a) the closed applier action set, (b) the prompt that enumerates it, (c) the server
  gate that enforces it, (d) the frontend reconciliation against the actual server
  commit list.
- Build a "rendered-output verifier" pattern as a reusable check: after marking an
  item applied, optionally compare the live external resource against what we expect.
  Expensive; reserve for high-stakes operations.
- In code review, when a PR adds an "is_automatable" or similar LLM-emitted flag, ask:
  "What stops the LLM from setting this true for something that can't actually be
  done?" If the answer is only the prompt, that's not enough.
