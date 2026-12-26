---
title: A coverage check can pass while the register it covers is incomplete (OSR-02 capability map review)
source: JengoWork task 4927 review, owner/jengo PR #3 (merged 9bed8ac), 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [review, completeness, capability-map, distribution, osr, check-tools, cp1252]
relevance_to_jengo: The Full-to-Public compile rests on docs/CAPABILITY_MAP.md. A map that is "consistent" but silently omits whole capability families would let those families be dropped without anyone deciding to drop them.
---

# A coverage check can pass while the register it covers is incomplete

## What happened

OSR-02 (board 87) delivered `docs/CAPABILITY_MAP.md` in the private distribution repo `owner/jengo` (trunk-only, PRs target `main`): 25 Full Jengo capabilities, each with a five-part lineage and an include / generalize / defer / exclude decision, plus a rationale row for all 83 baseline files, plus `tools/compile/capability-map-check.py`. The check passed (83 files / 83 rows / 25 capabilities). It still missed the task's own first-listed examples.

## Three findings, one pattern each

1. **File coverage is not register completeness.** The check proves every *shipped* file maps to a capability. It cannot see a capability that has no shipped file, because such a capability only exists if the author put it in the register by hand. The task text named "research" explicitly; the register had none. Full Jengo has a research-intelligence protocol ("claim accountant, not storyteller"), a networked-science protocol, an expert-panel protocol, falsifiability and antifragility tests, random-exploration and serendipity protocols, and a human-agency-preservation protocol (about 200 KB), none with a decision.
   - **Test to run:** (a) grep the task text for every capability noun it lists and confirm each has a register entry; (b) list the source system's `protocols/`, `skills/`, `rules/` directories and ask of each family "which register row holds its decision?". Cheap (two `ls`, a few `head -14`), and it is the only check that sees an absent row.
   - **Fix used:** reviewer added C26 research, C27 structured critique, C28 exploration, C29 human agency (all DEFER or GENERALIZE with an owner task), extended the C07 and C10 deferred lists, and added a "mapping scope" finding telling future authors to add a new C number instead of folding a family into a neighbour.
2. **A finding's count is a claim.** The map said "one stale cross-reference" (`COMMUNICATION.md`). A `grep -rn "jengo-business-public" baseline` showed 4 identity protocols, 9 lines, and one target (`src/constitutional/`) that does not ship at all. When a findings list says "N occurrences", grep the whole tree for the pattern's prefix, not the first hit. Also read each hit: `cross-layer-sync.md:317` matched the prefix but is a conceptual layer-name example, not a link.
3. **A check tool crashed on its own failure path.** The failure message for a broken lineage contains `←`; printing it on a Windows cp1252 console raised `UnicodeEncodeError`, so the problem list was lost (exit code was still 1). The implementer's "fails on 5 planted defects" never planted a lineage defect. Fix: `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`. **Plant one defect per check type and run them under the host's default console encoding**, not only the ones that print plain ASCII. See [[windows-python-cp1252-unicode-trap]].

## Review mechanics worth remembering

- `owner/jengo` merge route: vault credential (classic PAT, admin+push), `gh pr merge N --squash --delete-branch` from a non-git directory; the ambient `GH_TOKEN` is <ambient-account> and keyring accounts are dead. Fetch/push over SSH alias `github.com-owner` worked for the worktree.
- Fixing small documentation gaps inside the PR (reviewer commit, then merge) avoided another todo -> review round; the verdict comment on the PR lists exactly what the reviewer changed, so the implementer's record stays honest.
- Lineage "source" lines remain agent-written and generalized (task example says "theology"; the map says moral-philosophy traditions, matching `docs/COMPILATION.md`). Left as a named uncertainty for the OSR-16 human read, review_confidence 68.

Related: [[osr-03-4928-review-<github-org>-jengo-name-is-taken-transfer-not-trivial-verify-deliverable-on-github]], [[review-modular-checker-shared-field-unconsumed-869cf620x]].
