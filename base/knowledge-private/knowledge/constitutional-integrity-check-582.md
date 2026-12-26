---
title: Constitutional Integrity Check (startup hash verification)
source: ClickUp task 582
type: tool
date_integrated: 2026-08-26
tags: [security, startup, identity, integrity, self-protection]
relevance_to_jengo: Jengo's behavior is entirely downstream of a handful of files (BOOTSTRAP.md, CORE_IDENTITY.md, zero-tolerance.md, seven-principles.md, CLAUDE.md). This is the first mechanical (non-LLM) check on whether those files are still what the owner signed off on.
---

# Constitutional Integrity Check

## Core Claims

1. Repo access control alone is not a defense against a compromised session or attacker
   silently editing a constitutional file — before this change, Jengo would just load
   the new content and behave differently with no alarm.
2. A mechanical check (SHA-256 compare, not LLM reasoning) run as the literal first action
   of every session closes that specific gap: it can catch a tampered file before its
   content is ever read as authoritative.
3. Separating the signed reference into a different repo from the files it protects turns
   "edit a rule file" and "also update its own alibi" into two deliberate, separately
   auditable git operations instead of one.
4. This is detection-and-friction, not a hard write boundary: whoever can legitimately
   amend the files could in principle also re-sign them. This was accepted explicitly
   rather than blocking the task on it.

## Key Concepts

- **Constitutional files**: the small file set Jengo's behavior is downstream of —
  BOOTSTRAP.md, CORE_IDENTITY.md, zero-tolerance.md, seven-principles.md, CLAUDE.md.
- **Signed reference**: `jengo-registry-machine/constitution-hashes.json` — SHA-256 per
  file, plus the commit each repo was at when signed, plus who authorized the signing.
- **Re-signing**: the deliberate act of updating the signed reference after a consented
  change — a separate, reviewable git commit, never automatic.
- **Detection vs. boundary**: a check that raises an alarm on tamper is not the same as a
  mechanism that prevents tamper. This system is the former. A real boundary needs a
  privilege split (just-in-time access to signing).

## Architecture / Mechanism

`jengo-bootstrap.ps1` (Phase 0, step 0 — the literal first executable action of every
session) now ends by calling `tools/verify-constitution.ps1`:

- computes a live SHA-256 for each of the 5 files,
- compares against `jengo-registry-machine/constitution-hashes.json`,
- on match: silent pass, `exit 0`,
- on mismatch: prints a halt banner naming the file(s) and a `git diff` against the
  commit the reference was signed at, writes an entry to the the owner inbox, sends a
  WhatsApp alert, `exit 1` — which makes `jengo-bootstrap.ps1` `throw`.

`BOOTSTRAP.md` step 0.5 explicitly instructs: if step 0 throws, stop, don't proceed to
step 1, don't trust any constitutional file's content, wait for the owner.

Re-signing (`-Resign -SignedBy "<name>"`) recomputes all 5 hashes, prints old-vs-new per
file so an unintended change riding along with an intended one is visible before it's
signed away, and writes the update **locally only** — committing/pushing it is a separate
step, by design.

## Implications for Jengo

- This is the first time Jengo's own startup sequence includes a check that isn't "read
  and follow instructions" — it's "verify the instructions weren't tampered with, before
  reading them as instructions." A qualitatively different kind of self-protection than
  anything else in the startup sequence.
- The honest framing matters: documentation (protocol doc, inbox notification text, this
  knowledge doc) consistently calls this a "tripped alarm," never a "lock." Overclaiming
  what a check like this actually stops would itself be a form of the sycophancy/
  overconfidence pattern the anti-sycophancy protocol exists to counter.
- Two unrelated, real, pre-existing bugs surfaced purely because this task needed WhatsApp
  delivery to genuinely work (not just look wired up): `whatsapp-bridge.ps1`'s vault
  lookup called a script that doesn't exist, and its hardcoded endpoint was dead. Both
  fixed. This is a small instance of a recurring pattern in this codebase — a
  notification/integration path that was written once, never exercised, and silently
  bit-rotted. See "Connections" below.

## Connections to Existing Knowledge

- `jengo-knowledge-private/knowledge/dual-vault-desync-prod-credential-rotation-not-propagated.md`
  — same family of bug: a credential path that looks wired up but was never actually
  exercised end-to-end.
- `jengo-system-private/rules/zero-tolerance.md` Rule 6 ("Never skip startup — identity
  loss = system failure") — this check is a mechanical enforcement layer underneath that
  rule, not a replacement for it.

## Actionable Takeaways

- When wiring any notification/alert path in this codebase, verify delivery live before
  trusting it — "the code calls the right function" is not evidence the function works;
  three other scripts in the same repo (`morning-team-briefing.py`, `wa-reply-poller.py`,
  `update-autonomous-wa-config.py`) already used a different, live contract than the one
  `whatsapp-bridge.ps1` shipped with. A quick cross-check against sibling callers would
  have caught the drift without needing to hit the dead endpoint first.
- When a task's own "how to review" section asks for something only a human can ultimately
  judge (here: "did the reference come from a the owner-approved state"), route to `testing`
  even with a fully green self-verification — that judgment isn't the agent's to make.
