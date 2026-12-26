---
title: "Experiment 2026-09-06-scanner-filing-rules: verdict unknown - no new scanner was built, the two non-conforming ones were fixed by a server gate (task 5750)"
source: JengoWork task 5750 (experiment-gate, backlog dispatch), 2026-10-18
type: pattern
date_integrated: 2026-10-18
tags: [experiment-gate, verdict-unknown, scanner, jengowork-filing, score-gate]
relevance_to_jengo: a "read this doc before building a scanner" rule is only testable when someone builds a scanner; check what actually drove a fix before crediting the doc.
---

# Experiment 2026-09-06-scanner-filing-rules: verdict `unknown`

**Proposal:** `events/session.jsonl:567` (task 2585, commit `88f5f57`): `skills/experiment-gate.md` now carries four rules for
any scanner that files JengoWork tasks (refined/backlog not todo; per-finding scores; dedupe against full history;
batch per finding class). Expected: future scanners follow them instead of repeating the 35-tasks/day flood.

## Evidence

- jengo-agi history since 09-06 has no new scanner. The only scanner-filing change is PR #269 (task 5357, merged
  10-17): the experiment-gate stale-proposal nag and the knowledge-graph contradiction flag were still creating
  unscored `todo` tasks (breaking rules a and b) and were moved to backlog. The note on that work
  (`jengo-agi-unscored-todo-creates-422-on-taskmanager-creation-gate-5334-5357.md`) attributes the problem to
  TaskManager's score gate, not to the doc; no 5357 transcript shows the doc being read.
- Of the retained transcripts naming the doc, none is a scanner-building session.
- Today's own nags (5750-5752) are filed at backlog but with no scores and one task per experiment, so rule b is
  still unmet by the live scanner.

## Why `unknown`

Neither `worked` (no scanner was built after consulting the doc) nor `failed` (nobody tried and ignored it). Listing it
as rejected would be wrong.

## Reuse

- Re-judge when the next scanner is built; check that session's transcript for the doc read.
- The nags could set the four scores at creation like the harness flags do; that is the cheap, doc-independent fix.
