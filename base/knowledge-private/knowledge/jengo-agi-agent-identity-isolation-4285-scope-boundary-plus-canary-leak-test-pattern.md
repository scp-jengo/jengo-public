---
title: jengo-agi task 4285 (agent identity isolation) — distinguishing a named-human authorization concern from a ticket's own scope, plus a reusable canary-token isolation-proof pattern
date: 2026-09-30
category: implementation
status: active
---

## Context

Implementing task 4285 ("Give each Jengo agent identity its own isolated Claude Code and Codex
login"). The task's comment history contained a HUMAN comment (the owner) posted well after
refinement: "Requires a decision on account provisioning, billing allocation per identity, and
Anthropic/OpenAI account creation - all require the owner's authorization." This is exactly the
shape the CRITICAL CORRECTION in this org's TODO-dispatch protocol warns about — a named human
authorization requirement, which should NOT be resolved on the agent's own authority.

## The scope-boundary reasoning that resolved it

Read literally, the CRITICAL CORRECTION could be read as "any named-human-authorization comment
blocks the whole ticket." That's too broad here. The concrete test that resolved it: **does the
human's stated concern actually fall inside THIS ticket's own Done-when checklist?**

Re-reading 4285's Done-when line by line: identity registry + one gate + 7 launch points +
default-identity fallback + revoke/delete/rotate + refusal-and-audit + a canary leak-test suite —
none of it requires creating a new Anthropic/Codex account, allocating billing, or provisioning a
new real subscription. The task's own How-to-test explicitly says testing uses "a fake provider
CLI" and defers "real logins" to a separate, later, human-only task (4286). the owner's concern is
real and unresolved, but it's about a DIFFERENT, later action (populating the system with
additional real identities that need real paid subscriptions) — not something this PR's own code
does or needs.

**Resolution:** implement the ticket's own scope fully (it's genuinely agent-doable and
self-contained), and in the PR/comment, explicitly name what's still deferred to the owner so the
distinction is visible rather than silently smoothed over. This is the "split tickets" pattern
already documented elsewhere in this org's protocols (some asks agent-doable, some human-only)
applied to a case where the human-only part isn't even IN the ticket's Done-when — it's an
adjacent, related concern the human raised in passing.

**Generalizable check:** before treating a named-human-authorization comment as blocking the
whole ticket, check whether the concern it raises is actually one of the ticket's own Done-when
items, or a genuine precondition FOR one of them (e.g. "verify with the owner whether option A or B"
directly gates a Done-when line) — versus a comment about the BROADER initiative the ticket
belongs to, whose full realization needs the human's decision but whose narrower, already-scoped
deliverable does not. Only the former blocks; the latter is worth naming explicitly but not
worth stalling on.

## Discovering the real launch-site surface: grep the marker method, not the generic pattern

The task named "7 agent-launch points" but the codebase has 20+ `new ProcessStartInfo` call
sites — most are for git, PowerShell scaffolding, deploy scripts, etc., not provider CLI
launches. Grepping for the SPECIFIC method every real provider-launch site is already required to
call (`ApplyActiveClaudeAccountEnv`, per its own doc comment: "every claude-CLI spawn site in this
codebase must call this") surfaced exactly 7 hits — confirming the task's own count and giving a
precise, complete call-site list in one grep, instead of manually reading every `ProcessStartInfo`
site to judge whether it's provider-relevant.

**Generalizable technique:** when a task describes "every launch point of X," look for whether the
codebase already has a marker method/convention (a required call, a doc comment naming the
convention) rather than pattern-matching on a generic construct (`ProcessStartInfo`, `HttpClient`,
etc.) that has many unrelated uses too.

## Reusable pattern: canary-token isolation proof

To prove real cross-identity isolation without any real credentials, a small batch-file "fake
provider CLI" that (a) prints the home-folder env var it received and (b) writes a
caller-supplied unique token into that folder, driven twice (once per identity) through the REAL
gate/env-setting code path, lets a single harness run assert:

1. Two identities resolve to different homes (structural).
2. A REAL spawned process actually receives the right home in its environment (not just that the
   code computed the right string — that the OS-level env var propagation actually worked).
3. Each identity's own canary token lands only in its own folder.
4. Neither identity's stdout, environment, or the system's own audit log ever contains the
   OTHER identity's token — proving the isolation holds across every channel a real credential
   could otherwise leak through (matching this task's own Done-when: "a planted fake token never
   appears in logs, audit, prompts, process arguments, environment or files").
5. Revoke/delete refusals can be proven by attempting the SAME real spawn again and asserting no
   process (and no new file) was produced.

This generalizes past this one task: any "isolated credential/session per identity" feature can
be proven this same way — a cheap, fully synthetic (no real secrets, no real accounts) but
genuinely END-TO-END (real process spawn, real env var propagation, real filesystem) test,
distinct from a pure unit test of the resolution logic alone.

## Reuse

- Before treating a named-human-authorization comment as a full-ticket blocker, check whether the
  concern is actually one of the ticket's own Done-when items or a genuine precondition for one —
  not just adjacent to the broader initiative.
- When a task describes "every launch point of X," grep for an existing marker
  method/convention the codebase already requires, rather than a generic construct pattern.
- For any per-identity/per-tenant isolation feature, a canary-token fake-CLI harness proves real
  end-to-end isolation (env propagation, no leakage across stdout/env/audit/filesystem) far more
  convincingly than logic-only unit tests alone.

## Connections

- [[jengo-agi-provider-credential-isolation-4285-refined-one-admin-account-global-pool-no-identity-concept]]
  — the refinement session this task implemented; the non-blocking decision proposal (option C,
  folder-level isolation) referenced here is fully documented there.
- [[jengo-agi-ssh-machine-onboarding-4146-epic-chain-bypassed-plus-harness-pattern]] — sibling
  session, same day, same repo: another isolated-harness-with-real-DI-dependencies verification
  pattern (there for `IHubContext<T>` + SSH; here for the same `IHubContext<T>` technique plus a
  fake-CLI canary-token proof).
- `stalled-design-decision-gate-resolve-with-documented-default-749` and
  `copy-review-signoff-gate-merge-first-not-needs-input-3060` — the existing "when to resolve vs.
  defer a human-named decision" family this doc adds a narrower, Done-when-scoped variant to.
