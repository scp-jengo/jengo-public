---
title: A Jengo-built security control that watches Jengo needs a trust anchor outside Jengo's own tool reach
source: ClickUp task 869em86hm refinement, 2026-08-19
type: pattern
date_integrated: 2026-08-19
tags: [security, refinement, trust-boundary, checks-and-balances, self-monitoring]
relevance_to_jengo: recurring class of backlog/design task where the naive spec is unbuildable as stated
---

# A Jengo-built security control that watches Jengo needs a trust anchor outside Jengo's own tool reach

## Core Claims

1. Task 869em86hm asked for a startup integrity check: hash Jengo's constitutional files (BOOTSTRAP.md, CORE_IDENTITY.md, zero-tolerance rules, seven-principles.md, system-private CLAUDE.md) at boot, compare to a signed reference "stored OUTSIDE the repos it protects... a location the agent process cannot write," halt+notify on mismatch.
2. On this specific host, that constraint is not satisfiable by file placement alone: Jengo's own Bash/PowerShell tool calls run as the *same Windows user* as any legitimate session. There is no OS-level separation today between "Jengo acting normally" and "a compromised Jengo session." Any location a legitimate session can write to (a vault entry via `vault-simple.ps1 -Action set`, a file anywhere on disk, a git push) a compromised session can write to identically.
3. This means "store the reference outside the git repos" is necessary but not sufficient — a compromised session can just re-sign the reference to match its own tampered files, and the check passes cleanly while lying.
4. A real fix needs one of: a genuinely separate OS account/filesystem ACL Jengo's own user lacks write access to, a different physical/logical host, or a manual human step for every legitimate amendment (the owner re-signs by hand, outside any Jengo session).
5. This is not a one-off — sibling task 869ekut3y ("JIT vault access: temporary scoped vault keys with phone-tap approval") hits the exact same underlying gap (an approval channel that must be reachable by the owner but NOT unilaterally satisfiable by Jengo) and is itself still sitting at `needs input` for that reason.

## Key Concepts

- **Trust anchor**: a piece of state or a decision point that the system being monitored cannot itself alter. Security value of any "checks and balances" control is entirely a function of how good the trust anchor is — a control anchored inside the same privilege boundary as the thing it watches is security theater, not a real control.
- **Privilege boundary vs. repo boundary**: "outside the repo" is a *content* boundary (git history, file location) — it says nothing about *write privilege*. On a single-user dev box, every repo and every vault CLI sits inside one privilege boundary (the Windows user account Jengo's shell tools run as).

## Key Relations

- A hash-reference-based integrity check is only as strong as the write-boundary protecting the reference, not the hashing algorithm.
- Self-monitoring architecture (Jengo checks Jengo) structurally cannot supply its own trust anchor — this is the same "substrate cannot be its own monitor" principle the originating task itself named from the Seven Principles.
- Any future backlog item shaped like "Jengo enforces X against a compromised/malicious version of itself" inherits this same gap until a real external trust anchor exists on this host.

## Architecture / Mechanism

Refinement resolved this NOT by inventing a technical answer (there isn't a good one available today on this single Windows-user host) but by naming the gap explicitly in Technical notes, posting it as an open question, and moving the task to `needs input` rather than `refined` — following the existing PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE pattern for tasks whose Done-when hides a live judgment call. See the dispatch-prompt guidance and `knowledge/todo-task-own-dod-requires-pre-implementation-human-goahead.md` for the general form of this gate; this doc documents the specific *security-architecture* flavor of it.

## Implications for Jengo

- When refining any future task in the security/checks-and-balances cluster (TOTP, JIT vault approval, constitutional integrity checks, anything framed as "prevent a compromised session from doing X"), check first whether the task's own acceptance criteria assume a privilege separation that doesn't exist on this host. If so, don't spec a technical answer alone — name the gap and route to `needs input`, same as this task.
- Don't treat "store it outside the repo" as sufficient evidence of a real security boundary in future reviews of this class of PR — verify the reviewer/implementer actually addressed *write privilege*, not just *file location*.

## Connections to Existing Knowledge

- `jengo-knowledge-private/knowledge/todo-task-own-dod-requires-pre-implementation-human-goahead.md` — the general pre-implementation gate pattern this is a specific instance of.
- Sibling task 869ekut3y (JIT vault access, phone-tap approval) — same underlying gap, independently arrived at `needs input`.
- `jengo-system-private/rules/seven-principles.md` — "the substrate cannot be its own monitor" is the principle this whole task originated from; this doc is the concrete case where that principle bites during implementation planning, not just philosophy.

## Actionable Takeaways

- Future refinement sessions hitting a "Jengo secures itself against itself" task: check for this gap before drafting Done-when criteria, not after.
- If/when the owner resolves the write-boundary question for 869ekut3y or 869em86hm, that resolution likely generalizes to the whole cluster — worth revisiting both tasks together once either unblocks.
