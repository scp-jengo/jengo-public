---
title: Reported "missing-space concatenation" bug traced to a real <br/> line break — not a code defect
source: ClickUp task 869em83bu (a client Insights, Chat page i18n refinement), 2026-08-19
type: pattern
date_integrated: 2026-08-19
tags: [clickup-refinement, i18n, a client-insights, ai-bug-reporter-triage, diagnostic-fork]
relevance_to_jengo: refines how refinement sessions should triage claims from automated/AI bug reporters before writing them into Done-when acceptance criteria
---

# Reported "missing-space" bug traced to a real `<br/>` — not a code defect

## Core Claims
1. A bug ticket claimed a recurring "missing-space concatenation" bug on a client Insights' Chat page sidebar promo card, citing exact broken strings in 3 languages ("Ontdek hetvolledige register", "Entdecken Sie dasvollständige Register", "Explore thecomplete register") and explicitly asserted it was "the same bug class found earlier on the About page stats" (referencing task 869em07u9 / PR#1133).
2. Direct investigation (whole-repo grep for the exact card text + reading the CSS rule for the containing element) found the actual source (`bi-react-i18n.php:111,557`, rendered via `ChatHistorySidebar.tsx:156` with `dangerouslySetInnerHTML`) uses a literal `<br/>` line break: `'Explore the<br/>complete register'` / `'Ontdek het<br/>volledige register'`. No CSS `white-space`/`nowrap` override exists on `.bi-chat-sidebar__cta-title` that would collapse a `<br/>` into a run-together string.
3. A real browser renders this as two lines, not the reported single run-together string with no space at all — the two symptoms are structurally incompatible (a `<br/>` produces MORE separation than plain text, not less).
4. This is NOT the same bug as 869em07u9/PR#1133 (`bi_century_milestones()`), which was a genuinely missing `bi_stm()` wrap around otherwise-adjacent label text — a different root cause than what's reported here, despite the ticket's explicit claim they're the same class.

## Key Concepts
- **AI-bug-reporter text-extraction artifact**: when a bug report is produced by an automated/AI page-checking pass (not a literal human eyeballing a rendered screenshot), the checking tool may flatten DOM text via something like `.textContent`/`innerText`-without-newline-handling or a raw text-scrape that drops block-level/`<br/>` elements without substituting whitespace. This can synthesize a "missing space" symptom that never appears on an actual rendered page.
- **Structural incompatibility test**: if the reported defect (no space, single line) is the OPPOSITE of what the actual markup would produce (forced line break = more separation, not less), that's strong evidence for artifact over real defect — stronger than the general "clean on both readings" diagnostic-fork case, because the code doesn't even bracket the claim.

## Key Relations
- Grep-across-repo + CSS-override check ⇒ conclusive disconfirmation (not just "inconclusive, ask reporter") when the claimed symptom is structurally incompatible with the found markup.
- A multi-issue ticket where 3/4 sub-claims are confirmed real bugs and 1/4 doesn't reproduce should NOT be blocked wholesale into `needs input` — write the 3 real items into Done-when normally, and document the 4th as a named, investigated non-reproduction in Technical notes, explicitly left OUT of Done-when with a "screenshot and re-file if it still reproduces" instruction. This differs from `knowledge/refinement-diagnostic-fork-needs-reporter-facts-not-the owner-decision.md`, which applies when investigation is genuinely inconclusive on both readings — here investigation was conclusive against the claim as literally stated.
- A ticket's own claimed cross-reference ("same bug class as X") is not evidence — verify it against the actual prior fix (`git show` the referenced commit/PR) rather than accepting the reporter's framing.

## Implications for Jengo
- When refining any i18n/text-bug ticket sourced from an automated page-checking pass (creator account not a known human teammate; description reads like a systematic per-locale sweep), treat exact quoted "broken" strings as a hypothesis to verify against the actual source, not a given.
- Verification recipe: grep the whole repo (both PHP/theme and React/frontend trees) for the exact reported text or its EN source string; read the CSS for the containing selector for any `white-space`/`display` override; if the found markup would produce a DIFFERENT symptom than reported (not just "no bug found", but a symptom in the opposite direction), write up the non-reproduction explicitly rather than either (a) blindly folding it into Done-when as a fix task, or (b) sending the whole ticket to `needs input` over one sub-claim when other sub-claims are solid.

## Connections to Existing Knowledge
- [[refinement-diagnostic-fork-needs-reporter-facts-not-the owner-decision]] — sibling pattern for genuinely ambiguous (not disconfirmed) diagnostic forks.
- [[a client-about-timeline-i18n-869em07u9-pr1133-review]] — the actual, different, missing-`bi_stm()`-wrap bug this ticket's description incorrectly claimed shared a root cause with.
- [[stale-comment-claiming-shared-content-locates-missing-wiring]] — related but opposite: that pattern is about a stale comment correctly pointing at real shared/missing wiring; this one is about a reporter's shared-cause claim NOT holding up under investigation.

## Actionable Takeaways
- Don't take a bug reporter's "these are the same bug class" claim at face value — verify against the actual prior fix before writing "root cause TBD, same as X" into a refined spec.
- A structurally-incompatible reproduction attempt (found markup would produce the opposite symptom) is strong enough evidence to exclude a sub-claim from Done-when outright, with a documented reason — this is a faster, more decisive outcome than the "needs input, ask the reporter" branch reserved for genuinely inconclusive investigations.
