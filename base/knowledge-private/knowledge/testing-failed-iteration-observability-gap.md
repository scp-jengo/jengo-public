---
title: TESTING FAILED iteration loops often signal an observability gap, not a functional bug
source: ClickUp task 869ck7dvh (knowledge source crawler) — PR #271, #435, #515
type: pattern
date_integrated: 2026-05-23
tags: [agent-orchestration, debugging, testing, ui, observability]
relevance_to_jengo: When the same ClickUp task returns TESTING FAILED across multiple PRs that all "fix the functionality", the next agent must ask whether the user can actually *see* the fix — not whether the fix works.
---

# TESTING FAILED iteration loops often signal an observability gap

## The case

ClickUp task 869ck7dvh: "crawling another site as a source only finds the homepage. it should crawl all the pages of that site."

Three rounds of PRs were merged before the user stopped reporting TESTING FAILED:

| PR | What it shipped | User response |
|----|------------------|--------------|
| #271 | Multi-page crawl via same-domain link extraction (up to 50 pages) | "Testing failed: I'm not seeing any of the pages of the crawled source under content" |
| #435 | 4-tier strategy: SEO God plugin → WP API → sitemap → link extraction | "testing failed: its not importing the pages of the site as content (not even the homepage)" → after re-test: "TESTING FAILED: ... 12,500 tokens ... this does not show if any pages are imported and if so which ones. I'm suspecting that nothing is imported at all." |
| #515 | **Surfaced** `CrawledPageCount`, `CrawlStrategy`, list of crawled URLs in the UI. Zero changes to crawl logic. | (pending) |

The 12,500-token figure in the last failure comment is the giveaway. PR #435 was *already* fetching content from dozens of pages — the token count proved it. But the UI showed only the homepage snippet and a token number, so the user kept concluding "nothing got imported."

## The pattern

When a task receives `TESTING FAILED` across multiple PRs that each claim to fix the same functional bug, check this *before* writing more business logic:

1. Does the data model carry enough information to let the user verify success?
2. Does the UI surface that information?
3. Is the user's mental model of "did it work?" answerable from what they see on screen?

If the answer to (3) is no, the next PR should be a visibility PR, not another functional PR. Otherwise the cycle repeats: each functional PR ships a real improvement that the user can't perceive, the task gets re-queued, the next agent reads "TESTING FAILED" and reaches for the wrong tool.

## Why agents miss this

Agents read the task description ("crawler only finds homepage") and the latest failure comment ("only see homepage"), and conclude the crawler is still broken. The conclusion is wrong but it's locally rational — both signals point at "crawler." The signal that breaks the pattern (token count proves crawler is working) requires the agent to read the failure comment *adversarially*, not literally.

## The check

Before writing any code on a task that has ≥2 prior PRs marked TESTING FAILED:

- Look at any numeric/derived data the prior PRs already produced (token counts, row counts, durations, status enums).
- If that data proves the prior PR worked, the user is reporting an observability failure, not a functional failure.
- Ship the visibility — fields on the entity + UI surface — not more business logic.

## Implications for Jengo

- The watchdog/orchestrator should flag tasks where the comment thread contains numeric evidence of success alongside TESTING FAILED claims. That's a soft signal that the next PR should be a visibility PR.
- Agent prompts (`BuildTodoTaskPrompt`) could ask explicitly: "If the task has prior PRs and ongoing TESTING FAILED reports, has the user given numeric evidence that the prior PR actually worked? If yes, ship visibility, not logic."

## Connections to existing knowledge

- Related to [[diagnosticus-als-deugniet-mechanisme]] — the diagnose (crawler broken) reproduces because the diagnostic frame is the wrong frame.
- Related to [[economic-fairy-tale-power-empathy-feedback]] — broken feedback loops cause repeated wrong actions. Here the feedback loop was broken at the UI layer.
