---
title: a client Insights markdown-rendering "don't add DOMPurify unilaterally" guidance is now superseded by a dedicated security ticket
source: Task 869ecnnyc refinement session, 2026-08-01; shipped 2026-08-03 (PR #820)
type: pattern
date_integrated: 2026-08-01
tags: [clickup-refinement, a client-insights, xss, sanitization]
relevance_to_jengo: Corrects/qualifies pitfall #33 in skills/clickup-refinement.md now that the sanitization question it deferred has its own ticket.
---

**RESOLVED 2026-08-03:** Task 869ecnnyc shipped as PR #820 (`fix/869ecnnyc-sanitize-proposer-html`,
branch pushed to `develop`, task moved to `review`). The shared helper landed exactly where
predicted below: `backend/frontend/src/utils/sanitizeHtml.js`, exporting `sanitizeHtml(html)`
and `renderMarkdown(text)`. `dompurify@^3.4.12` added to `package.json`. All 8 actual
`dangerouslySetInnerHTML` call sites were fixed (the ticket's own "7 render sites" undercounted
by one — `ChatMessage.jsx`'s cited line 207 had drifted to line 213 by the time of the fix, an
unrelated intervening commit had added lines above it; the file:line citations in a security
audit finding are a snapshot at audit time, always re-grep for the current count rather than
trusting the cited number literally). Pitfall #33 in `skills/clickup-refinement.md` has been
updated in place to point at this new helper. See `jengo-knowledge-private/knowledge/security-audit-file-line-citations-drift-recount-dont-trust.md`
for the general line-drift pattern.

# a client Insights markdown-rendering sanitization decision is now owned by a dedicated ticket

## Core Claims

1. `skills/clickup-refinement.md` pitfall #33 (render-markdown-bug family) previously instructed: when a ticket asks to "add markdown formatting" to a new render site in this repo, mirror the existing unsanitized `marked.parse()` pattern and explicitly do NOT "unilaterally bolt on DOMPurify mid-refinement" — because that repo's established convention, at the time, was unsanitized `marked()` output for same-trust AI content.
2. Task 869ecnnyc (security audit finding H3, task 869eckpa0) is a DEDICATED ticket whose entire purpose is to change that convention: add DOMPurify and sanitize every `marked()`/raw-HTML `dangerouslySetInnerHTML` sink in `backend/frontend/` (7 confirmed sites), because the content in question is NOT same-trust: it can be written by lower-privilege roles and, once approved, rendered unescaped for admins (a stored-XSS class of problem, now fixed).
3. Once this ticket ships (once it reaches `todo`→PR merged→`done`), pitfall #33's "no DOMPurify exists, don't add it unilaterally" premise is FALSE for this repo — a shared sanitized helper will exist. Any future ticket in this repo asking to add a new markdown-render site should mirror the NEW sanitized helper, not the old unsanitized `const md = (text) => ({ __html: marked.parse(text || '') })` pattern.
4. Confirmed during this refinement (verified against `origin/develop`, 386 commits ahead of the local checkout — always fetch fresh): several files each independently defined an IDENTICAL local `md()` helper (`marked.parse(text || '')`, no sanitizer) rather than importing a shared one, and other sites called `marked()` inline or rendered raw HTML with no processing at all.

## Implications for Jengo

- Before applying pitfall #33's letter to a future a client Insights markdown-render ticket, check task 869ecnnyc's status. If it's `done`/merged, the correct move flips: reuse the new sanitized helper (likely landing in `backend/frontend/src/utils/`), not the old bare `marked.parse()` pattern.
- The duplicated per-file `md()` helper (3 copies, byte-identical) is itself worth flagging to the implementer as a consolidation opportunity — encoded in this ticket's Technical notes already, but worth remembering as a recurring shape in this codebase (see the WP-sync "duplicated logic across sibling methods" family, pitfall #89, for the general pattern of copy-pasted per-file helpers silently diverging or needing synchronized fixes).

## Connections to Existing Knowledge

- Qualifies pitfall #33 in `skills/clickup-refinement.md` (render-markdown-bug, "don't unilaterally bolt on DOMPurify").
- Sibling pattern: [[refinement-security-audit-batch-follow-up-tasks-pattern]] — this ticket is one of 11 follow-ups from one security audit.

## Actionable Takeaways

- When 869ecnnyc ships, update pitfall #33 in `skills/clickup-refinement.md` to note the exception (a shared sanitized helper now exists) rather than leaving the old "don't add DOMPurify unilaterally" text unqualified indefinitely.
