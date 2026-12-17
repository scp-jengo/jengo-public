---
title: A freshly written ticket can duplicate a feature shipped days ago: check the repo's own changelog first
type: lesson
tags: [engineering, review, process]
---

# A freshly written ticket can duplicate a feature shipped days ago: check the repo's own changelog first

A short, human-typed request ("let an admin delete an inactive board" and "toggle hiding inactive boards") looked like net-new work. The first half had been built, tested, merged and deployed two days earlier, recorded in the repo's running agent changelog. Only the second half (the toggle) was genuinely missing.

Existing duplicate checks only fire for particular shapes (an "evaluate and merge PR" title, bulk imports with byte-equal bodies, migration footers). None cover "someone filed a ticket for something an agent shipped recently, without knowing". On a repo where agents ship several PRs a day, that is a recurring case.

Check before drafting any feature-shaped spec:
1. Grep the repo's changelog or progress file for keywords from the ticket.
2. If there is a match, confirm it is actually live, not just merged: `git merge-base --is-ancestor <fix> origin/<default>` and compare the deployed commit from the deploy status file.
3. If it is a pure duplicate, post a reconciliation comment instead of a new spec; if it is partial, narrow the ticket to what is truly missing.
