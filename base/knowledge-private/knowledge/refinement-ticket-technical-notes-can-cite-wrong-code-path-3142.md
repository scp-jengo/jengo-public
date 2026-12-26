---
title: A backlog ticket's own Technical notes can cite the wrong (unused) code path
source: JengoWork task 3142, refinement session 2026-09-10
type: pattern
date_integrated: 2026-09-10
tags: [refinement, clickup-refinement, code-verification]
relevance_to_jengo: refinement sessions trust a draft ticket's own Technical notes as a starting
  pointer into the codebase; this is the second-order failure of that trust when the ticket's
  author named real, existing files that turn out not to be the ones actually exercised by the
  live path the Problem statement describes.
---

# A backlog ticket's own Technical notes can cite the wrong (unused) code path

## Core Claims

1. `clickup-refinement.md`'s existing quality check ("every file path in Technical notes is
   confirmed-existing") is necessary but not sufficient — a file can exist, compile, and be
   entirely correct on its own terms, and still be dead code with respect to the bug the ticket
   describes.
2. The tell is a codebase with two parallel implementations of the same concept, one older/richer
   and one newer/simpler, where only one is actually wired into the live request path.
3. Confirming "wired in" means finding the DI registration or the direct reference from the
   endpoint/handler that actually runs — not just that the type exists and implements a
   plausible-looking interface.

## What Happened

A draft ticket about verifying an authentication assertion for real (instead of accepting a stubbed one) arrived at refinement with a well-formed Problem/Solution/Done-when spec and Technical notes pointing at two files in a federation library, describing a stub that "accepts a well-formed response."

Reading those files showed the opposite of what was described: the verifier in that library already failed closed for the unsupported method. Grepping for the library's challenger type anywhere in the actual web API project (the thing an HTTP client talks to) returned zero hits: the library was not referenced by the live app at all.

The real flow lived in the web API project, a separate, simpler, independently-built implementation of the same concept, with a different shape than the ticket assumed. The real gap was different from, and larger than, the one the ticket described, and sat in a different file than the ticket named.

## Key Relations

- Two independently-built abstractions for the same concept (a rich one with the right interface
  shape, a simpler one that's actually live) is itself evidence the rich one may be unused —
  check DI wiring/call sites before trusting either as "the" implementation.
- A ticket's own prose (Problem/Technical notes) is authored by a prior pass (human or agent) that
  can make the same file-exists-therefore-relevant mistake the refinement skill's own check is
  designed to catch at a shallower level.

## Implications for Jengo

- When a ticket's Technical notes name specific files, treat "do these files exist" as step one,
  not step done. Step two: confirm those files are actually reachable from the live request path
  the Problem statement describes (grep for the interface/class name across the consuming
  project, not just its own project).
- If they are not reachable, the refined Technical notes must say so explicitly and repoint to
  the real path — silently keeping the original (wrong) pointer sends the next implementer to
  edit dead code while the real gap ships untouched.
- This changes scope estimates too: a "stub that needs a real verifier plugged into an existing
  interface" (small effort) and "the live path has no such step at all, needs a new
  field on the wire contract plus new storage plus new verification" (larger effort) are very
  different tickets that happen to read almost identically from the Problem statement alone.

## Connections to Existing Knowledge

- Sibling case, different codebase: `a client project-version-tracking-1680-pr2-feedback-hazina-drift.md`
  — same genre of "don't trust a stated file/branch pointer, verify the actual state it claims."
- `clickup-refinement.md` pitfall list already covers "confirmed-existing" file paths (line ~224);
  this extends it to "confirmed-live" for Technical notes specifically.

## Actionable Takeaways

- Added a short pitfall line to `clickup-refinement.md` codifying this check.
