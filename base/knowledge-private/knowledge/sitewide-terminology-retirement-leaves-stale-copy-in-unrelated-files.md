---
title: Sitewide terminology retirement leaves stale copy in unrelated, non-obvious files
source: task 869egbvpy (a client Insights, onboarding tour content), 2026-08-15
type: pattern
date_integrated: 2026-08-15
tags: [content-verification, stale-copy, i18n, verification-gate, ui-terminology]
relevance_to_jengo: recurring task shape — "make text X match the site" tasks require reading the site's actual behavior, not just the file named in the ticket
---

# Sitewide terminology retirement leaves stale copy in unrelated files

## Core Claims

1. A PR that removes a confusing UI term from its primary location (e.g. the header nav) is scoped to that component — it does not, and cannot reasonably, grep every other file in the codebase for the same term. The PR's own verification (Playwright render, "confirmed zero 'Vault' text anywhere") is honest and correct for the surface it tested — it just doesn't cover surfaces that display the same concept independently (an onboarding tour's static copy, an About page's CTA button).
2. This produces a specific, detectable, agent-doable defect class: N deliberately-retired terms live on in M unrelated files, each one invisible to the retirement PR's own review because none of them were touched by it.
3. A task literally worded "make the texts match the site" is an explicit invitation to go find this class of defect — but only if the agent treats "the site" as the live behavior (grep the whole theme, read what the button/nav actually renders now) rather than trusting the copy file's own header comment, which itself was written before the retirement happened and can be stale by construction.

## Key Concepts

- **Retirement PR** — a PR whose job is to *remove* a UI term/feature from one surface (nav, a specific page) because it tested badly (confusing, unclear).
- **Orphaned copy** — text elsewhere in the codebase that names the same retired term, written before the retirement and never revisited, because nothing connects it to the retirement PR's diff.
- **Literal-match verification** — the retirement PR's own "confirmed zero 'Vault' text anywhere" claim is true only within the files it rendered/grepped; it is not a claim about the whole repo.

## Key Relations

- Retirement PR removes term from surface A → orphaned copy on surfaces B, C... survives untouched → a later "content accuracy" task on surface B is exactly where the orphan surfaces, usually described vaguely ("texts need updating") rather than naming the specific stale term.
- `AGENT_PROGRESS.md`'s dated entries are a better oracle for "was X actually retired, and why" than grepping git blame — the retirement PR's own entry stated the reason ("people didn't understand the word") and confirmed scope ("checked `.bi-nav__vault` isn't referenced anywhere else in the theme or react-frontend"), which is itself evidence the entry's author only checked THAT term's CSS class, not every English-language occurrence of the word "Vault" in unrelated PHP data arrays.

## Architecture / Mechanism

Detection recipe used successfully on 869egbvpy:
1. Read the target copy file's own header/inline comments for any staleness flag ("draft content", "flagged for review", "pending content finalization") — these often gate a whole task on "wait for content to be final," but the comment predates a real retirement PR the reviewer never revisited.
2. For every distinct target/selector the copy claims to describe, independently verify against the current template: does the nav item/button this step targets still carry the name the copy uses? `grep` the exact word (not just the CSS class) across the whole theme, not just the directly-related component files.
3. Check `AGENT_PROGRESS.md` for any entry naming the same term for removal — it will state the reason and the scope actually checked, letting you infer what was NOT checked (a data file, a different page's CTA).
4. Also check load-bearing FACTUAL claims (a search feature's claimed searchable fields, a numeric count) against the actual backend/query implementation, not just naming/terminology — the same "wrote it once, never revisited" failure mode applies to claims of fact, not just brand names.

## Implications for Jengo

- When a task says "update copy/text to match the site" with no further specifics, do NOT wait for a human "content is final" signal by default — first do the grep-and-verify pass above. Often the real gap is a concrete, well-evidenced, low-risk textual correction (rename a retired term, drop an unsupported claim) that's fully agent-doable right now, not a judgment call requiring human content authorship.
- A prior agent's "recommend leaving this gated on content finalization" conclusion should be treated as a hypothesis to verify, not a settled fact — especially when it cites no specific in-progress content task by ID. On this task, the earlier conclusion (in ClickUp comment history) turned out to be too pessimistic: the actual remaining gap was concrete and fixable in one session.
- When you find one instance of this defect class, grep sitewide for the same term before closing — a second orphan (an unrelated page's own stale button) is likely still out there. File it as a small separate follow-up rather than folding it into the current PR's scope.

## Connections to Existing Knowledge

- Sibling pattern-class to `refinement-technical-notes-stale-by-implementation-time.md` (a ticket's own technical notes go stale by the time of implementation) — this is the same failure mode but for shipped, still-live PHP data files rather than ticket prose.
- Sibling to `review-duplicate-hardcoded-option-list-drifts-stale-869egxt0e.md` — both are "a value was hardcoded/copy-pasted once and nothing re-syncs it when the source of truth changes" bugs.

## Actionable Takeaways

- On any "content/copy accuracy" task, run a live grep-and-cross-check pass (target selectors, claimed feature lists, backend-claimed capabilities) BEFORE concluding the task needs to wait on a human content decision.
- When you fix one stale-terminology instance, grep the whole repo one more time for the same term — orphans travel in twos.
