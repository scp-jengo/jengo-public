# a client Insights: chat/agent tools bypass HTTP-layer authorization

Found while implementing a "restrict the public chat" task (2026-07-31) and confirmed a third
time on a follow-up task the same day.

## The pattern

The backend authorizes write/admin actions at the controller layer, via role attributes on the
action. Such an attribute only fires when the HTTP pipeline dispatches to that specific action;
it provides **zero** protection if some other code path calls the same underlying service method
directly.

The chat's "create change proposal" tool (used by both the chat service and the agent executor)
called the same shared service method the guarded controller action uses internally, but without
ever going through the guarded action. Before the fix, the tool had no role check of its own, so
a low-privilege identity (the public chat's intended backend identity) could create proposals
through the chat that the same identity would be refused outright if it called the HTTP endpoint
directly.

The same shape recurred in two further places:

- The public list/detail endpoints exclude soft-deleted and quarantined records by default; the
  chat tools ran no such status filter at all, a second independent instance of the tool layer
  silently exempting itself from a restriction the equivalent HTTP endpoint enforces.
- A new read tool for an evidence/observation layer was added to both agent surfaces at once
  without checking the caller's role, while the controller gating the same data was curator-only.
  The sibling write tool needed no fix, because it already always created records in the safest
  state regardless of caller. The gap was caught by a human reviewer reading the PR, not by an
  automated sweep.

## Why it happened

The tool layer was built to give an LLM broad, convenient access to the domain, and an earlier
fix (price redaction) covered one restriction specifically, not the general principle that any
restriction enforced on the HTTP endpoint must be re-enforced in the tool, because the tool
bypasses the endpoint entirely.

## The fix

- The tool now checks the caller's role before calling the shared service method, deliberately
  reusing the same role names the controller gates on, not a parallel vocabulary.
- The list/get/search tools now exclude soft-deleted and quarantined records, mirroring the
  controller's default.
- Other tool-driven quick-action endpoints that ran the full tool loop without any role
  restriction got role attributes added.
- The observation read tools filter to the publicly visible subset for non-privileged callers.

## Reusable checklist for chat/agent tool changes

Before adding or reviewing a chat/agent tool, ask: **"Is there an HTTP controller action that does
the same underlying write/read, and does it have a restriction (role gate, status filter,
redaction) this tool does not replicate?"** The tool layer has a track record of being built for
LLM convenience first and audited for parity second. Every occurrence so far was in a *new* tool
added for a *new* feature, not a regression in an old one, so this is a pattern in how new tools
get built. Any task that adds a new tool touching data an existing role-gated action already
restricts should add the matching checks in the same PR rather than waiting for review to catch
it a third or fourth time.

## Related

- [[a client-platform-triple-agent-tool-registry]] - background on how many places register chat
  tools in this codebase (why gaps like this are easy to introduce once and miss twice).
- [[review-time-stale-baseline-diverged-repo-false-regression-check]] - the base repo's local
  `develop` was far behind `origin/develop`; always fetch and create worktrees from
  `origin/develop` explicitly, never from the bare `develop` ref.
