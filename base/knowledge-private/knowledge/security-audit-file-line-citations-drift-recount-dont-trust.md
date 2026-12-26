---
title: Security-audit file:line citations and site counts drift between audit and fix — always re-grep, never trust the cited count
source: Task 869ecnnyc (a client Insights, security audit 869eckpa0 follow-up), 2026-08-03
type: pattern
date_integrated: 2026-08-03
tags: [security, code-review, clickup, audit, xss]
relevance_to_jengo: General pattern for any follow-up task derived from a security/code-quality audit report — the report is a snapshot, the codebase keeps moving.
---

# Security-audit file:line citations drift — recount, don't trust

## Core Claims

1. A security audit (e.g. `docs/audits/<task>/FINDING.md`) captures file:line citations and a
   site count ("7 render sites") at the moment it was written. Every commit that lands on the
   base branch between the audit and the follow-up fix can shift line numbers or even change
   the true count, with zero mechanism keeping the citation in sync.
2. On task 869ecnnyc, the audit (869eckpa0) cited exactly 7 file:line locations across 5 files
   for unsanitized `marked()`/raw-HTML `dangerouslySetInnerHTML` sinks. A fresh `grep -rn
   "dangerouslySetInnerHTML"` against `origin/develop` at fix time found **8** sites — the same
   5 files, but `components/chat/ChatMessage.jsx`'s cited line 207 had drifted to line 213
   because an unrelated intervening commit added 6 lines of comment/code above it. The 8th
   site wasn't new-and-missed; it was the same site the audit already counted, just renumbered.
3. The correct response to a "cited count doesn't match what I found" mismatch is: re-verify by
   grepping the actual sink pattern (`dangerouslySetInnerHTML`, `marked(`, `marked.parse(`) and
   fix everything the grep surfaces — not to treat the mismatch itself as a signal that
   something is wrong with the task, and not to stop at exactly N sites because the ticket said
   N. The Done-when checklist's job is to name the vulnerability class and give a starting
   pointer, not to be a literal, still-accurate line-number index by the time anyone reads it.
4. This generalizes beyond XSS: any audit-derived ClickUp task (role/permission grep counts,
   hardcoded-secret counts, N92-style "list of files needing migration") should be treated the
   same way — the audit's own numbers are a lower bound / starting point, verified live at fix
   time, never assumed still exact.

## Implications for Jengo

- When implementing any task whose Done-when list says "all N sites/files (full list in
  preserved comment)": re-derive the list yourself via grep/search BEFORE implementing, and
  reconcile the count with the ticket's stated number rather than blindly matching it. If they
  differ, trust your fresh grep, not the ticket text — but do read every citation the ticket
  gives to make sure grep didn't itself miss something (e.g. a different code path with an
  equivalent unsanitized-render pattern that doesn't literally match the same grep string).
- Don't flag a discrepancy like this as a task-authoring bug in the ClickUp comment unless it
  changes the actual verdict (e.g. a site the ticket named no longer exists at all, meaning a
  prior fix already covered it — that IS worth surfacing, per the "already-shipped sibling"
  family of checks). A pure line-number drift with the same underlying site present needs no
  comment — just fix it and move on.

## Connections to Existing Knowledge

- [[a client-insights-markdown-render-sanitization-decision-superseded]] — the specific ticket
  this pattern was extracted from.
- General relative of the "merged-PR grep verification misses wrong test assertions" and
  "phased-roadmap comment merged phases never linked back to ClickUp" families in
  `jengo-system-private`'s TODO-dispatch prompt: audit/report-derived text is a claim about a
  past state, always re-verified against current code before acting on it.

## Actionable Takeaways

- Before implementing an audit-derived fix task, run the grep(s) implied by the vulnerability
  class described (not just the literal file:line list) and use that as the authoritative site
  list for the PR.
