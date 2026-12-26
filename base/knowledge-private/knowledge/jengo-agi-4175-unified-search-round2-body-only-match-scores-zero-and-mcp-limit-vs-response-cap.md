---
title: Unified Jengo search (4175) round 2: a match the owning system found but did not show scores 0, and an MCP limit that overflows its own response cap
source: JengoWork task 4175, jengo-agi PR #281 (review round 2, merged bfe16cf, 2026-10-17)
type: pattern
date_integrated: 2026-10-17
tags: [jengo-agi, unified-search, jengomail, mcp, relevance, review, probe]
relevance_to_jengo: Any later source (GitHub, infrastructure, service-bus) or consumer of /api/search merges heterogeneous search results; both traps below recur in any such design. The upstream contracts themselves are in the round-1 note.
---

# Unified Jengo search, round 2: two traps found after the upstream contracts were right

Round 1 (see `jengo-agi-unified-search-4175-upstream-contracts-of-work-meet-knowledge-mail-and-the-unpushed-superset-commit.md`)
fixed the upstream contracts. In round 2 I re-checked all four sources against each repo's `origin/develop`
(`git show origin/develop:path`): Work v2 list endpoint, Mail `MessageSummaryDto` + `X-Api-Key`, Knowledge
`search_knowledge`/`list_projects`, Meet `/api/search` all match. What was left were two design traps, found with a
throwaway probe test in the PR's own worktree (FakeSource + the real service, deleted before committing).

## Trap 1: relevance scored from returned text gives 0 to a match the owning system found elsewhere

The merge service scores every hit from its title + snippet, the only text a source returns. JengoMail matches the body
through IMAP but returns only the subject and a ~250-character preview, so a message with the word deep in the body
scores 0 and sorts last. Probe: 25 Work hits with the word in the title plus 5 body-only mail hits, default limit 20 ->
20 results, none from mail, while `sources[].count` for mail said 5 and `complete` was true. A minimum score does not
fix it (anything above the minimum still outranks it); the real options are a share of slots per system or a per-system
"cut by the limit" count in `sources`. Filed as task 5733, documented in docs/unified-search.md.

Rule: when the owning system does the matching, a merge cannot assume the returned text shows why something matched.
Carry the system's own match evidence into the score, or report how many of its hits the limit cut.

## Trap 2: an MCP tool's limit maximum must fit the tool's response cap

`search_jengo` forwarded `limit` up to 100 to the loopback `/api/search` and read the answer through
`Get(path, cap: 60000)`. A hit is ~0.9 KB of JSON: 100 hits = 90,178 characters (probe), 20 hits = 18,205. The cap cuts
mid-object (`...(truncated)`), although the code comment promised "never cut mid-object". Fixed in review: the tool caps
`limit` at 40 (`McpConnector.SearchToolMaxLimit`); the HTTP endpoint still allows 100. Serialize the response at the
maximum limit before trusting a "pass the answer through whole" comment.

## Tooling gotcha from this session

A detached `( build; test ) &` subshell inside a `run_in_background` Bash call lets the tool call finish at once: the
"completed" notification then says nothing about the build or the tests. Poll the log for an explicit `TEST_EXIT=`
marker (an `until grep -q TEST_EXIT log; do sleep 5; done` loop) before reading results.

## Connections

- Round-1 note above (upstream contracts, read-the-upstream-not-the-client rule).
- `knowledge/review-modular-checker-shared-field-unconsumed-869cf620x.md` (same family: a computed field no consumer reads).
