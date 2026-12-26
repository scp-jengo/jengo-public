---
name: lango-3144-task-reconsider-adr-already-named-the-rejected-alternative
description: When a Lango task's Done-when says "reconsider the design, not just extend it", grep the cited ADR's own Alternatives-considered section first — it often already names and reasons about the exact alternative the task wants revisited
metadata:
  type: project
---

Task 3144 ("Strip the remaining forgeable identity headers") asked to close a gap in
`LangoHeaders.Forgeable` (X-User, X-Email, vendor names not covered) but explicitly required
more than extending the list: "The approach is reconsidered rather than only extended... Prefer
the allowlist" (How-to-review). Reading ADR 0021 (`docs/adr/0021-inbound-identity-headers-are-
stripped.md`) directly showed this reconsideration was not a fresh design question — its own
"Alternatives considered" section already evaluated an inbound allowlist, in almost the task's
exact words ("Allowlist inbound headers instead of denying a list"), and rejected it **"for now"**
with an explicit flag: "Worth revisiting for high-sensitivity targets as a per-target option."
Task 3144 is that revisit, arriving later as a separate ClickUp task rather than a linked
follow-up to the ADR.

**Why this matters for implementation, not just refinement:** [[lango-3147-adr-misread-hardened-
host-gates-onboarding-not-just-enforcement]] already established that a *refinement*-stage
pre-authored description can misquote what its cited ADR says, and the fix is to re-read the ADR
directly. This is the same discipline applied one stage later: at *implementation* time, when a
task says "don't just extend a design, reconsider it," the cited ADR's own Alternatives section is
usually the fastest way to find out exactly what shape of reconsideration is expected and why the
obvious alternative wasn't chosen the first time. It saves reinventing the tradeoff analysis and
tells you precisely which cost the ADR author already flagged as acceptable-later (here: an
allowlist breaking unenumerated ordinary-application headers, deliberately accepted in the new ADR
rather than avoided).

**Applying the repo's own ADR convention correctly:** `docs/adr/README.md` states "A record is
never edited to change a decision. If a decision is reversed, a new record supersedes the old one
and both stay." This means finishing the reconsideration is not just a code change — it requires a
*new* ADR (0031 here) rather than editing 0021's Decision text. A forward-pointer note (an
explicit `> **Update, ADR NNNN:**` blockquote) was added to 0021's Consequences section to help a
future reader land on the current design without editing what 0021 itself decided at the time. Any
future Lango task that revisits an ADR's own flagged-for-later alternative should follow the same
shape: new ADR, forward-pointer note on the old one, no edit to the old Decision.

**Generalizable check:** before implementing any Lango task whose Done-when uses reconsider /
revisit / stronger-form language about an existing mechanism, grep `docs/adr/*.md` for the
mechanism's name and read the matching record's "Alternatives considered" section in full before
designing anything. The reasoning — and often the exact rejected shape — is usually already
written down.
