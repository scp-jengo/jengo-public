---
title: SEO God AI Crawler WAF probe tested only one bot, missing bot-specific blocks (task 745)
source: task 745 (SEO God, JengoWork board 5), sibling task 563 / PR#686
type: discovery
date_integrated: 2026-08-26
tags: [seo-god, ai-crawler, waf, cross-task-symptom-check, worktree-discovery, single-instance-generalization]
relevance_to_jengo: confirms and adds a concrete instance to the existing CROSS-TASK SYMPTOM CHECK pattern (step 0.5) — worth citing in future TODO-prompt refinements as a worked example
---

# SEO God AI Crawler WAF probe tested only one bot, missing bot-specific blocks

## Core Claims
1. Task 745 described a real production symptom: two sites return
   HTTP 403 to GPTBot and ClaudeBot specifically, while PerplexityBot and normal browsers get 200
   — even though robots.txt is fully permissive for all bots.
2. A same-day sibling task (563, PR#686, merged hours before 745 was dispatched) had already
   shipped an `AiCrawlerChecker` with a robots.txt-based per-bot check AND a live edge/WAF probe —
   but the WAF probe fired only ONE request, using the FIRST bot in the configured list (GPTBot),
   and treated any block found as a blanket "block all AI bots" toggle.
3. That single-bot design cannot detect (or can only accidentally detect) a bot-*specific* WAF
   rule — the exact scenario task 745 was filed to catch. Whether the pre-existing check "happened
   to work" depended entirely on whether the first bot in the list was one of the blocked ones.
4. Neither `gh pr list --search 745` nor a ClickUp comment scan would ever have surfaced this —
   PR#686's title/body never mentions bot-specific blocking, and task 745 has zero comments. The
   only signal was a topically-named git worktree/branch (`seo-god-563`,
   `feature/563-ai-crawler-robots-check`) discovered via plain `git worktree list`.

## Key Concepts
- **Single-instance generalization bug**: code that probes ONE representative of a category (one
  bot, one region, one config) and generalizes the verdict to the whole category. Looks correct in
  the common case (a blanket toggle) and silently fails in the differentiated case (a rule that
  discriminates within the category).
- **Topical worktree/branch discovery**: `git worktree list` surfaces branches by name, independent
  of ClickUp task ID — this is the TOPIC-KEYWORD FALLBACK / STRUCTURAL CROSS-CHECK already codified
  in the TODO prompt (step 0 sources 3-4), but this occurrence is a clean example of it catching a
  *narrow remaining gap in an already-merged sibling*, not a duplicate-in-progress worktree.

## Key Relations
- Task 745's acceptance criteria ("sends requests with GPTBot, ClaudeBot, OAI-SearchBot,
  PerplexityBot, and Google-Extended ... flags any that return non-200") is-a superset of what
  PR#686 already shipped — the correct action was a narrow extension (probe every bot, not the
  first), not a fresh feature build.
- The existing `AiCrawlerOptions.Bots` default list already contained all 5 named bots (plus 2
  more) — the config layer was already correct; only the WAF-probe *logic* (`CheckWafBlockingAsync`
  in `AiCrawlerChecker.cs`) needed to loop instead of taking `.FirstOrDefault()`.

## Architecture / Mechanism
Fix: `CheckWafBlockingAsync` now runs `Task.WhenAll` over every configured bot's own probe
(same-shape GET with that bot's User-Agent), collects which ones came back blocked/challenged, and
reports either "AI crawlers are blocked at the edge" (all blocked — likely a blanket toggle) or
"Some AI crawlers are blocked at the edge: X, Y" (partial — a bot-specific rule), naming exactly
which bots. This matches the RobotsTxtAnalyzer's own per-bot verdict pattern already used one
function above it in the same file — the fix brings the WAF-probe half of the checker up to the
same granularity the robots.txt half already had.

## Implications for Jengo
- When step 0's structural cross-check (`git worktree list` / topic-keyword PR search) surfaces a
  same-day MERGED sibling PR whose description sounds like it covers the task, don't stop at "this
  is already done, no-op close." Read the actual shipped code against the task's own concrete
  acceptance scenario line-by-line — a merged PR proving a mechanism (WAF probing exists) does not
  prove the mechanism is exhaustive (probes every named bot).
- This is a live instance of the CROSS-TASK SYMPTOM CHECK guidance already baked into the TODO
  prompt (source 5): "diff the already-merged fix against THIS task's OWN acceptance criteria...
  this is usually a narrow coverage/test gap." Confirmed again here.

## Connections to Existing Knowledge
- [[seo-god-faq-schema-auto-generator-748-pr702-review]] — same repo, same day, another
  `AiCrawlerChecker`-adjacent audit checker (`FaqSchemaOpportunityChecker`) landed on develop
  between when this worktree was created and when this PR was pushed; both are instances of the
  SEO God technical-audit `Checkers/` pattern growing narrow, single-purpose checkers.
- Ties into the existing `gh-pr-list-open-state-false-empty-crosscheck-worktree.md` /
  `duplicate-ticket-different-id-active-wip-worktree-full-listing-scan.md` family — this is the
  "already fully merged, real narrow gap remains" branch of that same discovery method, not the
  "someone else is mid-implementation" branch.
- [[seo-god-github-cli-all-accounts-revoked-746]] — same session hit the exact same gh CLI dead-token
  issue that memory already documents; confirmed still true same day.

## Actionable Takeaways
- When auditing an audit-tool ("checker") for a class of external entities (bots, regions,
  languages, plans), always ask: does this check ONE representative or does it check the whole
  configured set? A `.FirstOrDefault()` on a config list feeding a live external check is a code
  smell worth grepping for on sight.
- `git worktree list` full output (not filtered by task ID) is cheap and worth running early even
  when a topic-keyword PR search comes up empty — a merged PR can leave its worktree behind long
  after the branch's last relevance to a *new* task's ID search.
