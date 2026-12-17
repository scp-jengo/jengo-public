---
title: Tickets created as a batch can carry implicit dependencies their bodies never mention
type: lesson
tags: [engineering, review, process]
---

# Tickets created as a batch can carry implicit dependencies their bodies never mention

Ten feature tickets were filed at once from one research document, all with the same tag, none referencing each other. One ticket's Done-when said "rotating it updates version history", but the data model had no version history at all, and building it was the entire scope of a sibling ticket in the same batch. Refined in isolation, the implementer would either build a second incompatible history store or silently drop the criterion.

Detection happens at the list level: query the list by the shared tag or source line and read all sibling titles. Nothing in an individual ticket body will tell you.

Rules:
- If a ticket cites a batch source or shares a tag with other open tickets, list the siblings before finalising acceptance criteria.
- If a criterion names a capability that does not exist yet (version history, audit trail, notification delivery), check whether a sibling's whole scope is building it, and record the dependency so work is sequenced correctly.
- This is a sequencing note between backlog items, not a reason to block on a human decision.
