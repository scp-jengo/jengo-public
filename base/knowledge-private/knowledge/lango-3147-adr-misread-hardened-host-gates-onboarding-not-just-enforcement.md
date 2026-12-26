---
name: lango-3147-adr-misread-hardened-host-gates-onboarding-not-just-enforcement
description: A Lango board-64 pre-authored (ADR-derived) backlog description can misstate its own source ADR, not just exceed the char cap — always re-read the cited ADR text before trusting the scope it states
metadata:
  type: project
---

Extends [[lango-board64-preauthored-adr-descriptions-exceed-charcap]]. That doc established that
board-64 backlog descriptions are pre-authored near-verbatim from `docs/adr/000N-*.md` in
`C:\projects\lango`, and reliably exceed the 2485-char refinement cap — trimming prose without
cutting Done-when items. Task 3147 ("Onboard Entra ID and on-prem AD for a client") showed the
same cap problem, but also a second, more important one: the pre-authored text can be **wrong
about what its own cited ADR says**, even while looking complete and well-sourced.

3147's original Technical notes read: "ADR 0023 makes the hardened host a precondition for
onboarding any external tenant · so this task can go as far as attaching the directory and
observing, and must stop before enforcement." That sentence quotes the ADR's trigger clause
correctly and then draws the wrong conclusion from it — it silently narrows "precondition for
onboarding" down to "precondition for enforcement," and uses that narrowed reading to justify
starting the onboarding work (Observe mode only) immediately.

Reading `docs/adr/0023-phase-1-runs-on-the-development-server.md` directly settles it: "Moving
Lango to its own hardened host is a precondition for enforcing anything in production **and for
onboarding any external tenant**. Either of those two events requires the move first." Onboarding
the client at all — even attaching an identity provider in pure Observe mode — is one of the two
gated events, not exempt from it. Cross-checking against task 3145 ("Move Lango to its own
hardened host") confirmed the same reading independently: 3145's own Technical notes state "This
task is a precondition for the client onboarding task on this board," with no enforcement-only
qualifier, and 3145 is itself sitting in `needs input` (its own decision proposal for which host
to provision, still unanswered).

**Why this matters for refinement on this board:** the ADR-derived text can pass every surface
check — structured correctly, cites the right ADR number, uses confident language — while
mis-transcribing the ADR's actual scope. Point 1 in the parent doc says "do not assume
well-formed already means nothing to do" for the char cap; this extends the same warning to
content correctness. When a pre-authored description states what an ADR "means" in its own
words, re-read the ADR file itself (they are short, single-purpose, and live in the repo) before
accepting that paraphrase, especially when the paraphrase is being used to narrow a stated
precondition.

**Resolution applied:** per
[[refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first]], a predecessor
chain — even one this session had to correct rather than merely name — is not itself grounds for
`needs input`. Rewrote Done-when's first item as `HARD PREDECESSORS: task 3145 ... and 3148 ...`,
corrected the Technical notes paraphrase, kept `value`/`effort` untouched (already non-null, 21/8,
still a reasonable estimate for the corrected scope), set `intent_confidence` to 85 (up from the
pre-seeded 78, since this session did the ADR-grounding work that resolved what was previously an
unverified paraphrase), and moved the task to `refined`. Task 3147 cannot actually be started by a
future TODO-dispatch agent until 3145 lands — that is expected and correct, not a refinement gap.
