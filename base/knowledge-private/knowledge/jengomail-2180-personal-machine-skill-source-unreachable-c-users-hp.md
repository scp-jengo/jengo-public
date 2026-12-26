---
title: Task cites a personal-machine C:\Users\<name>\ path as a source (not just E:\) — same "refine from ticket prose" resolution, different structural check
source: JengoWork task 2180, 2026-09-09, JengoMail
type: pattern
date_integrated: 2026-09-09
tags: [reference-asset-unreachable, personal-machine-path, jengomail, refinement, skills]
relevance_to_jengo: extends the existing "unreachable E:\ reference asset" family of
  knowledge to a second, distinct unreachability shape — a cited C:\Users\<username>\
  path where the username itself (a Windows user profile) does not exist on this
  orchestration host, not a missing drive letter.
---

# Task cites a C:\Users\<personal-name>\ path — profile absence, not drive absence

## Core Claims

1. Task 2180 (JengoMail: incorporate email-writing skills into the AI chat) cited four
   skill sources: `C:\Users\<user>\.claude\skills\cold-email`, `\emails`, `\copywriting`, and
   `<jengo-root>\jengo-system-private\skills\strategic-email-drafting.md`. On this
   orchestration host (a server account),
   `E:\` doesn't exist (matches the already-documented E:\-drive-absent pattern) — but
   the `C:\Users\<user>\` path is a DIFFERENT failure mode: `E:` maps automatically to the
   `C:` fallback per the standing convention (`jengo-system-private/skills/` mirrors
   `<jengo-root>\jengo-system-private\skills\`), and that fallback DID resolve
   (`strategic-email-drafting.md` was found and fully read). The `C:\Users\<user>\...` path
   has no such fallback — `HP` is not a Windows user profile on this host at all (`ls
   C:\Users` lists the server's accounts — no `HP`).
   It is presumably the owner's own laptop/desktop, reachable only by him.
2. The check for THIS unreachability shape is not `Get-PSDrive` (that only tells you
   about drive letters) — it's listing `C:\Users` and confirming the cited username has
   no profile there. Two structurally different "this lives on a different machine"
   checks for two structurally different path shapes.
3. The resolution is identical to the E:\-drive case regardless of which check applies:
   don't stall on `needs input` just because a cited source is unreachable. The ticket's
   own prose already summarized what each unreachable skill contained well enough to
   scaffold from (e.g. "cold-email (B2B outreach: subject lines, opening, CTA, follow-up
   sequences)") — write the refined spec using that summary, flag the gap plainly in
   Technical notes (name exactly which sources were/weren't reachable and why), and move
   to `refined`. Don't re-run the same dead-end search a second time on a later dispatch.

## Architecture / Mechanism

For a personal-machine path cited in a task, distinguish two shapes before concluding
"unreachable, use ticket prose instead":
- `<drive>:\...` where `<drive>` isn't `C:` → check `Get-PSDrive -PSProvider FileSystem`.
- `C:\Users\<name>\...` → check `ls C:\Users` (or `Get-ChildItem C:\Users`) for a profile
  matching `<name>`. A quick negative check across ALL profiles (not just the obvious
  guess) rules out a same-machine-different-account false trail before concluding it's a
  genuinely different physical machine.

## Implications for Jengo

- When refining (or implementing) any task that cites a `C:\Users\<name>\` source this
  session's dev-server account doesn't recognize, run the `ls C:\Users` check FIRST,
  cheaply, before spending an Explore-agent's search budget hunting for it repo-wide —
  confirmed in this session an Explore agent's own repo-wide grep independently reached
  the same "doesn't exist anywhere reachable" conclusion the direct `ls C:\Users` check
  would have given in one call.
- Same downstream behavior as the E:\ case: implement/refine from the task's own written
  summary, name the gap explicitly in Technical notes, don't treat it as a the owner-
  decision-fork (there's no genuine either/or here — nothing to decide, just a source
  file to eventually obtain from the owner directly during implementation).

## Connections to Existing Knowledge

- `task-cites-unreachable-e-drive-reference-asset-implement-from-written-spec-1304.md` —
  the parent pattern (E:\ drive absence); this doc is its C:\Users\<name>\ sibling.
- `jengo-agi-ecc-salvage-cluster-source-unreachable-1959-1962.md` — another instance of
  "cited external source unreachable from dev server, refine from ticket prose."

## Actionable Takeaways

1. `C:\...\<drive-letter>` unreachable → check `Get-PSDrive`. `C:\Users\<name>\...`
   unreachable → check `ls C:\Users` for the profile. Different check, same resolution.
2. Don't bounce to `needs input` for an unreachable *source* file when the task's own
   prose already summarizes its content well enough to draft from — reserve `needs
   input` for genuine either/or decisions or sources that are the ONLY carrier of
   irreplaceable facts (contrast: `a client-board23-galuchat-cabinet` case).
3. Name exactly which sources were and weren't reachable, in the refined ticket's
   Technical notes, so the implementer knows to pull the missing ones from the owner rather
   than assuming the drafted module content is authoritative.
