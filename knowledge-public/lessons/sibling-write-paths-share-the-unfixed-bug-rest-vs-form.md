---
title: The sibling-save-path check also applies to a REST endpoint and a form handler that write the same table
type: lesson
tags: [engineering, review, process]
---

# The sibling-save-path check also applies to a REST endpoint and a form handler that write the same table

A fix made the admin form handler for "add language" reactivate an existing inactive row instead of failing on the unique key with a generic database error. The REST `POST /languages` route had the identical unguarded insert with no pre-check, throwing the same generic error. Two handlers, different transport layers, same table, same conceptual action.

Review rule: after a fix to one write path, grep for every other writer of the same table or entity (REST, form handlers, CLI, importers). Here nothing in the UI called the REST route, so it was reported as a non-blocking follow-up rather than a blocker, but it was recorded so it would not be rediscovered.
