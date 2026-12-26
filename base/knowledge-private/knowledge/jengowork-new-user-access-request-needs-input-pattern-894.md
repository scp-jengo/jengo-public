---
title: "\"Give <new person> access to board X\" tickets are structurally needs-input, not refined"
source: JengoWork task 894 (backlog refinement, 2026-08-28, board 22)
type: pattern
date_integrated: 2026-08-28
tags: [clickup-refinement, taskmanager, jengowork, iam, access-control, needs-input]
relevance_to_jengo: recurring ticket shape — meeting-sourced tasks asking to onboard a real
  human team member onto JengoWork/IAM will keep appearing; this fixes the resting status
  so agents stop drafting a fully-buildable spec for something an agent can't finish alone
---

# "Give a new person board access" is a needs-input ticket, not a refine-and-build one

## Core Claim
Task 894 asked: "[client] toegang geven tot [board] en het Jengo AGI-project ... Vereist eerst
een IAM-account voor [client]." On the surface this reads like an ordinary access-control
ticket with a clear technical path (JengoWork's `BoardAccess` table, see
[[taskmanager-boards-have-zero-access-control-model]]). It is not buildable end-to-end by an
agent, for two independent reasons that both resolve to `needs input`:

1. **Missing required input.** Creating an IAM account needs the person's real email address.
   A meeting-transcript-sourced task will almost never carry that — it names the person, not
   their contact details.
2. **Human-gated action, not a missing-fact gap.** IAM (`<dev-host>`)
   account creation is `SuperAdmin`-only. Deciding who gets a real login credential to
   production systems is exactly the kind of judgment call the refinement skill's
   PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE reserves for the owner — an agent should not
   unilaterally provision authentication for a new human, even with the email in hand.

## Why this isn't a HARD PREDECESSOR case
The refinement skill draws a sharp line: a predecessor chain (another ticket not yet built)
stays `refined` with the predecessor named; a genuine external-input-or-judgment gap goes to
`needs input`. This ticket has no predecessor ticket — the blocker is a fact only the owner has
(the email) plus a decision only the owner should make (grant this person prod access). That is
the diagnostic: if the missing piece is "a fact/decision only the requester or a human owner
holds," it's `needs input`; if it's "unbuilt work already tracked as its own ticket," it's a
named `HARD PREDECESSOR` and the ticket still goes to `refined`.

## What COULD still be written into the spec
Even though the ticket can't be fully executed by an agent yet, the Definition of Ready is
still worth writing in full: Problem/Solution/Done-when naming the exact two boards and the
exact machine-checkable verification (`GET /api/users`, `GET /api/boards/{id}/access`), so
that once the email arrives the next session (agent or human) has zero re-investigation to do.
Writing the spec now and parking it at `needs input` is strictly better than leaving the vague
original two-line description sitting in `backlog` — see the general rule in
`refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first.md` for the
sibling distinction on predecessor chains specifically.

## Connections
- [[taskmanager-boards-have-zero-access-control-model]] — the `BoardAccess` mechanism this
  ticket's Technical notes rely on, plus the confirmed live API shape used to verify it.
- `todo-task-own-dod-requires-pre-implementation-human-goahead.md` — same gate, applied one
  refinement stage earlier (this doc documents the equivalent trigger for account
  provisioning specifically, not a general restatement).

## Actionable Takeaway
Before refining any "give &lt;name&gt; access to &lt;system&gt;" ticket sourced from a meeting
transcript: check whether that person already has a JengoWork `User` row (`GET /api/users`)
or an IAM account. If not, write the full spec anyway, then post one comment naming exactly
what's missing (email + the SuperAdmin go-ahead) and move to `needs input` — don't spend a
cycle trying to invent a workaround (e.g. guessing an email, or granting access to a
substitute account) for a gap that is fundamentally about a real person's identity.
