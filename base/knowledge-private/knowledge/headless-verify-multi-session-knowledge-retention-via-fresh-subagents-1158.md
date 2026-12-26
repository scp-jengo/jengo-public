---
title: Verifying a "run N sessions, check knowledge retention" acceptance criterion via fresh Agent-tool subagents
source: JengoWork task 1158 (board 5, jengo-cloud-workspace, PR #3 review)
type: technique
date_integrated: 2026-09-05
tags: [verification, headless-testing, agent-tool, memory-systems, review]
relevance_to_jengo: extends the existing "headless verification without a browser" pattern library (see jengo-system-private/CLAUDE.md's Available Tools section) to a new class of task — verifying a knowledge/memory-template system's actual cross-session retention property without needing a real deployed environment.
---

# Verifying multi-session knowledge retention via fresh Agent-tool subagents

## Core Claims

1. A review task whose "how to test" literally says "run 3 consecutive sessions in a fresh
   workspace, enter a fact in session 1, verify it's retrieved correctly in session 3" is fully
   verifiable in a review session, with zero real cloud provisioning, using the `Agent` tool.
2. Each `Agent` invocation starts with genuinely zero shared context (no conversation history,
   no memory of prior `Agent` calls in the same session) — this is the exact property a "fresh
   session" acceptance criterion needs, and it's available for free, without spinning up a
   second Claude Code process or a real machine.
3. Running 3 sequential `Agent` calls against the SAME on-disk directory (session 1 writes
   facts + follows the template's own wrap-up ritual; session 2 does an unrelated small task
   to prove continuity isn't accidental; session 3 is asked a question that requires recalling
   session 1's facts with no hint of what they were) produces real, falsifiable evidence: either
   the fact comes back correctly (and how the agent found it — which files, which section) or it
   doesn't.

## Key Concepts

- **Fresh subagent = fresh session, for this purpose.** The task being reviewed (jengo-cloud-workspace's
  knowledge-starter template) exists to be read by a real Claude Code session at the start of every
  session (CLAUDE.md auto-loads). An `Agent` call, told to explicitly read that same CLAUDE.md and
  follow its own conventions, reproduces the same information-flow shape closely enough to catch
  real defects in the template's instructions (ambiguous filing conventions, a wrap-up step that's
  hard to follow, a memory-index format nobody would actually maintain).
- **What this technique does NOT prove:** the real product's auto-load behavior on an actual
  provisioned cloud workspace (CLAUDE.md being loaded automatically by the real Claude Code CLI
  rather than a subagent being told to read it explicitly). State that gap plainly rather than
  implying full end-to-end coverage.

## Mechanism

1. Build a throwaway workspace directory outside any git repo and copy the exact template files
   under review into it (simulating what the product's own install/setup script would copy).
2. Launch Agent session 1 (`run_in_background: false`, sequential — each session needs the
   previous one's on-disk result) with a prompt that: (a) tells it to read the entry-point file
   explicitly, (b) gives it a realistic first-session user message containing 2-3 durable facts,
   (c) asks it to perform the workspace's own closing ritual using only what the files themselves
   say (not a paraphrase you invent), (d) asks it to report back exactly what it wrote/created and
   any ambiguity it hit.
3. Launch Agent session 2 with an unrelated small ask that requires it to first check what's
   already recorded (proves continuity + that unrelated activity doesn't corrupt the fact store).
4. Launch Agent session 3 with a question that requires recalling session 1's facts, phrased so
   it can't be answered from the question itself, and ask it to report which files it read and
   the exact facts pulled from each — this is what makes the result falsifiable rather than a
   vibe check.
5. Independently re-run any "idempotent copy" / "syntax check" claims in the PR (bash -n /
   py_compile / PS parser, then a real `cp -rn` against the now-modified directory) rather than
   trusting the implementer's own prose. A live simulation strengthens, but does not replace, the
   normal static verification.

## Implications for Jengo

- This closes a gap in the existing "no browser? still verifiable" pattern library: it wasn't
  previously documented that the `Agent` tool itself is the right instrument for a specific class
  of acceptance criterion — cross-session persistence/memory of a system whose real substrate is
  "instructions a future fresh session will read," not a database or an HTTP endpoint.
- Any future review of a knowledge-template, onboarding-doc, or "session N should remember session
  1" task should reach for this pattern by default instead of settling for a static read-through
  (which cannot show whether the instructions are actually followable) or a `feedback`-status
  "cannot verify, needs a real deployed environment" bounce (which stalls a task that's fully
  verifiable in the same session with 3 subagent calls).

## Connections to Existing Knowledge

- Sibling of the many "headless verify X without a browser" entries already logged in
  `jengo-system-private/CLAUDE.md`'s Available Tools section (isolated Kestrel harness,
  throwaway console harness + PyMuPDF render, esbuild SSR render, etc.) — same family of
  technique (reproduce the real mechanism cheaply and directly, rather than settling for a
  weaker proxy), applied to a new substrate (fresh-context subagents standing in for fresh
  Claude Code sessions).
- See `jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157.md` for the repo's own
  stacked-PR-on-feature/foundation convention this task's PR #3 followed.

## Actionable Takeaways

- Added a bullet to `jengo-system-private/CLAUDE.md`'s Available Tools > headless-verification
  list pointing future sessions at this pattern.
