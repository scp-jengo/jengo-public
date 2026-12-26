# Duplicate ticket, completely unrelated ID/title — found via memory recall, confirmed via `--search` (not title grep)

## What happened
JengoWork task 375 ("Embed Calendly behind 'Plan een gesprek' CTA", board 8 /
coachingplatform) and task 420 ("Agenda-link per tenant achter Plan een gesprek", PR #10)
were the exact same feature request, filed independently with unrelated IDs, different
titles (one English/product-name-flavored, one Dutch/generic), and zero cross-reference
in either task's description or comments. Task 375 had 0 comments and was dispatched as
plain TODO work.

None of the structural duplicate-detection sources that normally run first would have
found the sibling from task 375's own ID:
- Comment scan (source 1): 0 comments.
- `gh pr list --search "375"` (source 2): empty — PR #10's title/body never mentions 375.
- `git worktree list` (source 4): no worktree existed for 375 yet.
- `git log --all --grep 375`: nothing.

What actually surfaced it: this session's own MEMORY.md index already carried a one-line
entry for task 420 ("agenda-link per tenant") from a prior session, written with enough
specificity ("Calendly/agenda-URL", "beheer > Instellingen", "PR #10 opened") to
pattern-match against task 375's description on sight, well before any structural check
ran. Memory recall found it in under a second; the harness's own structural checks, as
literally written, would not have — with one exception (see below).

## The gap this exposed in TOPIC-KEYWORD FALLBACK
The existing fallback (BuildTodoTaskPrompt / AgentCoordinator.cs) told agents to grep PR
*titles* for a single guessed distinctive noun from the task title:
  gh pr list --repo <owner/repo> --state open --json number,headRefName,title | grep -i "<topic>"
Two problems, both hit here:
1. Title-only grep misses body-only matches. PR #10's title was "Agenda-link per tenant
   achter primaire CTA [420]" — the word "Calendly" (the obvious topic word from task
   375's title) appears only in the PR *body*, not the title. A title-grep for "calendly"
   returns nothing.
2. Picking only the single most product-specific-sounding word is a bad default for a
   paraphrased duplicate. A human re-filing the same request in different words often
   keeps the generic UI phrase (a button label, "CTA") and drops the vendor/product noun
   entirely, or vice versa — you don't know which was kept, so you need to try more than one.

Verified fix: `gh pr list --repo <owner/repo> --state all --search "<topic>"` uses
GitHub's server-side full-text search (title + body), and DOES find PR #10 for both
"calendly" and "CTA" — the exact two words a title-only grep missed for "calendly".
`--search` costs the same one API call as the grep approach; there's no reason to prefer
the weaker client-side grep.

## How to apply
- When running the TOPIC-KEYWORD FALLBACK, use `--search "<word>"` (full-text), not a
  title-only client-side grep, and try 2-3 candidate words: the product/vendor noun AND
  a generic UI phrase/quoted label from the task title.
- Don't treat an empty structural PR/comment/worktree search as proof a task is
  untouched — if the description matches a pattern already captured in this session's own
  memory index (MEMORY.md), that recall is a stronger, cheaper signal than re-running every
  structural check from scratch. Cross-check it, don't dismiss it because the formal
  duplicate-detection steps came back clean.
- This is a new instance of the general duplicate-ticket family (see
  [[a client-duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task]] and the
  harness's own 5d/4f duplicate-ticket clauses) but generalizes it further: those assume a
  near-identical ID string or an active worktree; this one had *neither* — only a
  semantically identical, differently-worded description.

## Outcome
Posted one comment on task 375 linking task 420 / PR #10, explaining why a second
implementation would conflict, and set task 375 to `blocked` (self-resolving once PR #10
merges — nothing agent- or human-actionable on 375 itself right now). Fixed
`AgentCoordinator.cs`'s TOPIC-KEYWORD FALLBACK text to recommend `--search` over
title-only grep, with multiple candidate words, for future dispatches.

See also: [[coachingplatform-agenda-link-420-pr10-opened]], [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]]
