---
title: jengo-components extraction — task's own "verify this assumption" flag can mean the named mechanism doesn't exist at all; preserve reality, don't invent it
source: JengoWork task 698 (jengo-components: deploy-wordpress.py extraction to scripts/py)
type: pattern
date_integrated: 2026-09-06
tags: [jengo-components, extraction, deploy-wordpress, premise-verification, done-when, starter-forward-reference]
relevance_to_jengo: applies to any extraction/refinement task whose technical notes flag an
  "Aanname: ... (verifiëren)" (assumption to verify) on a named technology/mechanism, and to
  any starter-tier task whose sibling already committed a forward-reference to this task's
  not-yet-created output
---

# jengo-components extraction — verified-false premise: preserve what exists, don't invent the assumed mechanism

## Core Claim

Task 698 asked to extract "deploy-wordpress.py (SFTP + WP-CLI)" from a client-platform, with a
Done-when item "SFTP-upload en WP-CLI-commando's zijn functioneel behouden" (functionally
preserved) and an explicit Technical-notes flag: "Aanname: volledige scriptfunctionaliteit
incl. subcommando's meenemen (verifiëren)" (Assumption: bring full script functionality incl.
subcommands along — verify). Grepping the actual source (`a client-platform/deploy-wordpress.py`,
`deploy-wordpress-plugin.py`, `deploy-wordpress-ftp.py`) showed the assumption was **false on
both counts**: every one of them uploads via plain `ftplib` FTP, never SFTP (the only SFTP/
paramiko code path in the repo is `deploy-wordpress-plugin.py`'s *production* target, a
different script the task didn't name as its source); none of them ever invoke a WP-CLI
command — plugin reactivation is a printed "go to wp-admin" instruction, not an automated
step. No `clean-stale-translations` subcommand (named in "How to review" as something to check
for) exists anywhere in the codebase.

This is the mirror image of [[jengo-components-extraction-dod-implies-behavior-source-lacks-694]]:
694 found a Done-when item naming a *specific missing behavior on an existing axis*
(accessibility: focus-trap, focus-restore) that should be **added** because the source's other
three behaviors on that same axis were already present and the gap was a small, well-understood
addition. 698's Done-when named an *entire mechanism that doesn't exist on any axis of the
source at all* (a different transport protocol, a CLI tool never invoked, a subcommand with no
code anywhere). The correct response diverges exactly here: inventing SFTP transport or WP-CLI
invocation from scratch would not be "preserving" anything — it would be fabricating a new
capability the source never had, under the cover of a Done-when item that merely assumed it
existed. The task's own "(verifiëren)" marker is the tell that the task's author already knew
this needed checking rather than trusted.

## Key Concepts

- **Distinguish two shapes of "Done-when names behavior the source may lack":**
  1. A *named refinement of a capability the source already has in some form* (694: three of
     four accessibility behaviors present, one missing) → verify, then **add** the gap; it's a
     small, in-character addition to real existing functionality.
  2. A *named mechanism absent from the source on every axis* (698: no SFTP anywhere, no WP-CLI
     anywhere) → verify, then **do not invent it** — preserve exactly what the real source does,
     and state the discrepancy plainly (PR body, README, ClickUp comment) so a human can decide
     whether genuine SFTP/WP-CLI support is a real, separately-scoped follow-up need.
  The differentiator: does *any* code path in the source already do a version of this, however
  partial? If yes, close the gap. If the search comes back completely empty for the named
  mechanism itself (not just a specific case of it), don't build it from a paraphrased task
  description — that description may itself be based on stale memory of a different script or
  project, which is exactly what an explicit "(verifiëren)" flag warns against trusting.
- **A DoD item's checkbox can still be satisfied vacuously and honestly.** "SFTP-upload en
  WP-CLI-commando's zijn functioneel behouden" is trivially true when there is nothing of that
  kind to lose — the honest move is to say so explicitly, not to silently mark the checkbox met
  without comment (which would look, to a later reader, like SFTP/WP-CLI support was verified
  present and preserved).

## A second, unrelated finding worth recording: a sibling starter task's code forward-referenced this task's not-yet-existing output as already real

Task 715 ("wordpress-plugin starter template", PR #27, merged before 698 started) shipped
`starters/wordpress-plugin/deploy-wordpress.py` — its own module docstring reads "Adapted from
the production WordPress deploy pipeline in jengo-components (scripts/py catalog)." At the time
PR #27 merged, `scripts/py/deploy-wordpress.py` **did not exist** — task 715 had only
COMPONENTS.md's catalog *row* (source: `a client-platform/deploy-wordpress.py`, quality: solid)
to go on, per [[jengo-components-starter-wordpress-plugin-no-sibling-coverage-715]]'s own note
that this ingredient was "directly reusable with no genericization gap" — but 715's own author
still had to hand-genericize it (tokenized `PLUGIN_SLUG`, `.secrets.json`-driven config, dropped
theme/Cloudflare/companion-plugin support) before the real scripts/py source existed, and wrote
the docstring as though citing an already-real canonical source. This is a **forward-reference
presented as present-tense fact** — harmless here (698 confirmed the starter's adaptation was a
reasonable subset of the real thing and left it untouched as a smaller, plugin-only variant),
but worth checking for on any future scripts/py (or other still-uncataloged-as-extracted)
target: grep sibling/already-merged starter or consumer code for a docstring/comment citing
"the production pipeline in jengo-components" or similar present-tense catalog claims before
assuming the canonical source referenced doesn't yet exist — the citing code is evidence of
INTENT, not evidence the canonical source is real yet, and its own adaptation is a useful
reference implementation to diff your extraction against once you build the real one.

## Implications for Jengo

1. When a task's technical notes explicitly flag an assumption to verify on a *named
   technology* (protocol, CLI tool, subcommand), grep the actual source for that technology by
   name before writing any extraction code. A zero-hit result across the whole named mechanism
   (not just one call site) means the task description is wrong on that point, not that the
   mechanism is subtly hidden — extractions should preserve the real source's actual behavior
   and flag the discrepancy, never synthesize the assumed-but-absent mechanism from scratch.
2. Separately, for any target this task's own COMPONENTS.md catalog row hasn't been "this repo:"
   annotated yet: check for a sibling/starter/consumer file that already forward-references the
   still-uncreated canonical path as if it were real — it's a free reference implementation for
   what the eventual generic API surface should look like, and worth diffing your own extraction
   against once written (this task's `scripts/py/deploy-wordpress.py` intentionally kept the
   starter's plugin-only variant as a smaller sibling rather than replacing or importing it).

## Connections to Existing Knowledge

- [[jengo-components-extraction-dod-implies-behavior-source-lacks-694]] — the mirror-image
  pattern (named behavior gap on an existing axis → add it, don't skip it).
- [[jengo-components-starter-wordpress-plugin-no-sibling-coverage-715]] — the refinement note
  that first catalogued deploy-wordpress.py as "directly reusable, no genericization gap";
  698 shows the genericization gap existed after all, just deferred to whichever task actually
  built the canonical scripts/py source.
- [[jengo-components-extraction-cluster-overview]] — parent cluster index.

## Actionable Takeaways

- Grep the source for a named technology by name (not just by symptom) whenever a task flags
  "(verifiëren)" on an assumption — a zero-hit result is a real, common outcome worth trusting,
  not a search failure to retry.
- Document any verified-false premise plainly in the PR body/README/ClickUp comment: preserve
  what's real, state what's absent, don't fabricate the assumed mechanism.
- Before building a not-yet-cataloged scripts/py (or any shared-component) target, check sibling
  starter/consumer code for a docstring/comment already citing it as if it existed — treat it as
  a reference implementation to reconcile against, not evidence the canonical source is real.
