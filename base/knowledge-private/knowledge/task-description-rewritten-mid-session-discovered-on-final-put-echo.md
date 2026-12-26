---
title: Task description rewritten mid-session, discovered only on the final status-PUT echo
source: JengoWork task 458 (coachingplatform, board 8), 2026-08-17
type: pattern
date_integrated: 2026-08-17
tags: [clickup, jengowork, scope-change, stale-context, verify-before-report]
relevance_to_jengo: prevents false-completion claims when a task's authoritative Done-when
  changes underneath an in-flight implementation session
---

# Task description rewritten mid-session, discovered only on the final status-PUT echo

## Core Claims

1. A task's description is not a stable snapshot for the lifetime of a single dispatch —
   a human (or a watchdog) can rewrite it while an agent is actively implementing against
   the version it was dispatched with.
2. Every prior "stale scope" pattern in this knowledge base (abandoned-worktree-reuse,
   phased-roadmap-merged-but-unlinked, etc.) covers staleness ACROSS sessions — a new
   session picking up an old worktree or an old description. This is the same failure
   mode WITHIN one continuous session: the description that was true at Step 0 stopped
   being true sometime during implementation, and nothing re-reads it until the very end.
3. The MANDATORY VERIFY-BEFORE-REPORT re-fetch (already required by the dispatch prompt
   to confirm a comment/status change landed) is the cheapest point to catch this — the
   PUT response for a ClickUp/JengoWork status change echoes the full current `description`
   field back, for free, in the same call that was already mandatory.

## What Happened

Task 458 was dispatched with a description whose part 3 ("code-terminologie migreren...")
was explicitly marked optional/deferred: *"Niet blind meenemen; eerst UI"* (don't take
this on blindly; UI first). The agent scoped and implemented exactly that — a UI-layer
i18n terminology swap, verified live, pushed to the shared PR. It posted a completion
comment and PUT the status to `review`.

The PUT response (echoed back by the API, same call) contained a DIFFERENT description
than the one in the dispatch prompt: a rewritten `**Oplossing**` section headed
`(beide delen VERPLICHT, besluit the owner 17-08)` — both parts now mandatory, with a
detailed, non-optional code/DB/API/tool-rename migration spec, and a `Done-when` clause
("grep op 'meditatie' in backend/frontend-src levert alleen nog ... compat-aliassen op")
that the shipped UI-only work does not satisfy. The rewrite happened same-day, mid-session,
while the agent was implementing the original scope.

## Key Relations

- A stale dispatch-time description is not proof that the current description matches it —
  only a live re-fetch is.
- The status-PUT echo is a zero-cost place to catch this: it was already going to be
  fetched as part of the existing MANDATORY VERIFY-BEFORE-REPORT step. No extra API call
  is needed to gain this protection — just actually read the returned `description` field
  instead of only checking `status.status`.
- Discovering this AFTER already posting a completion comment and changing status is not
  a dead end: the response is a correction, not a rollback of the real work. The already-
  shipped, correctly-scoped-at-the-time work stands on its own (real PR, real verified UI
  change) and should not be reverted — only the STATUS and the CLAIM need correcting.

## Implications for Jengo

1. When the final verify-before-report GET/PUT-echo shows a description that differs
   materially from the one used at dispatch time — specifically, a scope item that was
   explicitly deferred/optional has become mandatory, or the Done-when criteria no longer
   match what was implemented — treat this exactly like the STALE-SCOPE-VS-REWRITTEN-
   DESCRIPTION check for reused worktrees: do not let the newly-invalid completion claim
   stand.
2. Do not attempt to cram the newly-mandatory scope into the tail of the same session
   just to avoid a correction. If the new scope is large and carries real risk (e.g. a
   live-data schema rename, an AI tool-name/contract change with backward-compat
   requirements), rushing it increases the chance of a broken migration shipped as "done"
   — worse than an honest partial-completion correction.
3. Post ONE follow-up comment (not an edit — ClickUp/JengoWork comments aren't reliably
   editable via this API) that: (a) states plainly what shipped and is real/verified,
   (b) states plainly what the CURRENT description now additionally requires and why it
   wasn't attempted this pass, (c) reverts the status transition made under the stale
   assumption back to a status that reflects reality (usually back to `todo` if the
   newly-revealed scope is still substantially unimplemented and purely agent-doable —
   not `needs input`, since no human blocker exists, just more work).
4. This is a distinct trigger from the existing STALE-SCOPE-VS-REWRITTEN-DESCRIPTION check
   (4c in the dispatch prompt) — that one fires when REUSING AN ABANDONED WORKTREE across
   sessions and the description NARROWED. This one fires within a single continuous
   session and the description EXPANDED. Both are instances of the same underlying rule:
   the description in front of you right now is the only one that counts, and "right now"
   can change while you work.

## Connections to Existing Knowledge

- [[abandoned-worktree-reuse-reintroduces-cut-scope]] — same family, opposite direction
  (narrowing across sessions vs. expanding within one session) and opposite failure mode
  (shipping cut scope vs. under-shipping against grown scope).
- [[jengowork-task-put-description-utf8-mojibake-task397]] — same PUT-echo mechanism
  (the response body reflects live description state), different failure class.

## Actionable Takeaways

- Always read the `description` field in the MANDATORY VERIFY-BEFORE-REPORT response, not
  just `status.status` — it's already in the payload, at zero extra cost.
- A completion claim is only as good as the description it was checked against; re-verify
  that description at the moment of the claim, not just at Step 0.
