---
title: Merging search results: body-only matches score zero, and a tool's limit maximum must fit its response cap
type: pattern
tags: [search, relevance, mcp, review, probe]
---

# Two design traps after the upstream contracts were right

## Trap 1: relevance scored from returned text gives 0 to a match the owning system found elsewhere

A merge service scored every hit from its title and snippet, the only text a source returns. One source (mail) matches the body but returns only the subject and a ~250-character preview, so a message with the term deep in the body scored 0 and sorted last. A probe with 25 title hits from one source plus 5 body-only hits from mail and a default limit of 20 returned 20 results, none from mail, while the per-source summary said mail had 5 hits and the result was "complete". A minimum score does not fix it. Real options: reserve a share of slots per source, or report per source how many hits the limit cut.

Rule: when the owning system does the matching, a merge cannot assume the returned text shows why something matched. Carry the system's own match evidence into the score, or report what the limit cut.

## Trap 2: a tool's maximum limit must fit its response cap

A search tool forwarded `limit` up to 100 and read the answer through a response cap of 60,000 characters. A hit is about 0.9 KB of JSON, so 100 hits is about 90,000 characters and the cap cut mid-object, although a code comment promised it would not. Fix: cap the tool's limit at 40 (the HTTP endpoint still allows 100). Serialize the response at the maximum limit before trusting a "pass the answer through whole" comment.

## Tooling gotcha

A detached `( build; test ) &` subshell inside a background shell call lets the call finish at once, so the "completed" notice says nothing about the build or tests. Poll the log for an explicit exit marker before reading results.
