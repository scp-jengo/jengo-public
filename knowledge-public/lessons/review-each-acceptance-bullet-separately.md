---
title: A fix can implement the headline acceptance bullet and skip a second, separately listed one
type: lesson
tags: [engineering, review, process]
---

# A fix can implement the headline acceptance bullet and skip a second, separately listed one

A contact-lookup endpoint returned records across tenants because its query had no owner filter (an IDOR). The task's acceptance list had two bullets: scope by owner, and additionally scope by the requested account id as defense in depth. The task pointed at a sibling controller as the convention to copy. The PR added the owner filter, whose commit message read as complete and confident, and skipped the second bullet, even though the sibling had the account filter a few lines away.

The task's own suggested repro (two accounts, two owners) passes with only the owner filter, so running the documented test would not have caught the gap either.

Review rule: whenever acceptance has more than one bullet, tick each bullet against the diff separately. Do not accept a summary that names the right convention as proof the whole list is covered, and add a test that exercises the scenario only the second bullet protects.
