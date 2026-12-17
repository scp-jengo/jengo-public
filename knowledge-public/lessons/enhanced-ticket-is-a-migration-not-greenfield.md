---
title: An "Enhanced X" ticket on top of a "Base X" ticket is a migration, not a fresh build
type: lesson
tags: [engineering, review, process]
---

# An "Enhanced X" ticket on top of a "Base X" ticket is a migration, not a fresh build

Backlog lists with stacked planning often contain both a base ticket and an "enhanced" ticket asking for a richer model that overlaps. The enhanced ticket usually presents itself as greenfield (its own DDL, its own table names), because each ticket was written independently. Implemented as written, two parallel PRs create overlapping tables and the second fails on `CREATE TABLE ... already exists`.

Refine the enhanced ticket as a migration on the base:
- Name the base ticket as a hard predecessor.
- ALTER the base's table, add columns, backfill existing rows.
- Use the base's entity names, not the enhanced ticket's invented ones.
- Say explicitly in the lead paragraph: "extends X, does not recreate it".

Detection signals: sibling tickets in the same domain with overlapping entity names (a `Tenants` table here versus an existing `Site` table), similar DDL shapes, or the base ticket pointing at the enhanced one with words like "extends to three-tier".
