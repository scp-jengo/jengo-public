---
title: Review check — curated initial allow-list silently over-grants via default-enabled field
source: task 869edvxr7 (jengo-agi, WhatsApp allow-list config UI + toggle API Phase 1), 2026-08-04
type: pattern
date_integrated: 2026-08-04
tags: [code-review, allow-list, default-value-gap, whatsapp, concurrent-session]
relevance_to_jengo: Adds a reusable review check for a data-gap class the existing 22-check review prompt catalog didn't cover — code-correct implementations that still violate the task's own stated AC because a *data file*, not the code, was never updated to match a named curated subset.
---

# Review check — curated initial allow-list silently over-grants via default-enabled field

## Core Claims

1. When a task's own description names a curated INITIAL subset of an existing larger
   population (e.g. "Initial allow-list: five named team members" out of
   7 known contacts), and the implementing code gates behavior on a per-entity boolean field
   that **defaults to `true`/enabled when absent from the data file**, the code can be 100%
   correct and still ship a real AC violation if the data file itself was never updated with
   explicit values for every entity.
2. This is invisible to a code-only review: `git show` on the feature commit shows a clean,
   well-tested diff (`Enabled = ... ?? true` is a reasonable, defensible default for an
   *additive* field). The gap lives entirely in a separate data file the code commit never
   touches.
3. Two independent agent sessions can converge on the exact same fix (same enabled:true/false
   split) within about a minute of each other when the AC is unambiguous — this is the shared-
   config-repo variant of the already-documented concurrent-worktree-dispatch-detection pattern,
   but the collision surfaces as a **merge conflict on a config JSON file in a directly-committed
   shared repo** (`jengo-system-private`, no PR/worktree layer) rather than a PR race.

## Key Concepts

- **Curated-subset AC**: task text names specific entities out of a larger known set ("these 5
  of the 7 team contacts"), implying the others are deliberately excluded — not merely
  unmentioned.
- **Default-enabled field**: `prop.TryGetProperty("enabled", out var en) ? en.GetBoolean() : true`
  — a common, reasonable-looking pattern for backward-compatible additive fields, but it means
  "absent" and "explicitly true" are indistinguishable at read time.
- **Data-file gap vs code gap**: the commit message can claim "update contacts JSON with N
  initial allowed contacts" while the actual data file update never happened (verified via
  `git log -- path/to/data.json` in the data file's own repo, which can be a *different* repo
  than the one holding the code).

## Key Relations

- Curated-subset AC + default-enabled field ⇒ real risk that non-listed entities remain
  effectively enabled.
- Code review passing (build clean, diff matches every code-side AC bullet) does NOT imply the
  data-side AC (the specific named subset) is satisfied — these are separate verification
  surfaces when data and code live in different files/repos.
- This is the same underlying shape as the already-documented
  `a client-platform-scalar-snapshot-third-recurrence-datastatus` / whitelist-drift class of bug
  (a whitelist/snapshot never covering a field that becomes reachable for the first time) —
  except here the "whitelist" is literally a human-curated list named in the task description,
  and the "snapshot" is a live JSON config file in a config repo, not a C# collection.

## Architecture / Mechanism

Reproduced concretely in task 869edvxr7:
- `WhatsAppService.LoadContacts()`: `Enabled = ... TryGetProperty("enabled", ...) ? ... : true`
- `whatsapp-contacts.json` (in `jengo-system-private`, a *different* repo than the feature code
  in `jengo-agi`) had 7 contacts, none with an `enabled` key, because the file predated the
  feature (created 2026-06-30) and the feature commit's own message ("Update contacts JSON
  with 5 initial allowed contacts") never actually touched it.
- Result: all 7 contacts — including 2 explicitly excluded by the task's own text 
  — read as `Enabled = true`, and `WhatsAppOutboundRunner` (`if (!contact.Enabled) continue;`)
  would have auto-spawned AI reply agents for messages from them.
- A concurrent session (or the original implementer, in a second commit) independently pushed
  `60fe21c` to `jengo-system-private` setting the exact correct enabled:true/false split — this
  reviewing session's own fix, derived independently from the same task text, matched it exactly
  before the two collided on `git push` (rejected, non-fast-forward) and had to be merged.

## Implications for Jengo

- **New review check** (add to the review-prompt catalog style used in
  `AgentCoordinator.cs::BuildReviewTaskPrompt`): whenever a task names a curated subset of an
  existing larger set AND the code implements the gate via a field that defaults permissive on
  absence, grep the actual live data file for explicit values on every entity in the set — do
  not stop at confirming the code path is correct.
- **Cross-repo AC verification**: when a feature's code and its config data live in different
  repos (jengo-agi vs jengo-system-private here), a commit message's claim about updating "the
  other" repo needs independent verification via that repo's own `git log -- <path>`, not
  inherited from the code commit's prose.
- **Self-fix precedent reinforced**: consistent with the existing "PR already merged + finds a
  real gap → fix it yourself" pattern, but extended to the no-PR/direct-commit case: fixed
  directly in the shared config repo rather than bouncing to `todo` (no PR to bounce to), then
  discovered the fix was already redundant and resolved the resulting merge conflict by keeping
  the superset (concurrent commit also added `language`/`msgWindowStart` fields the phase-1 fix
  didn't need to touch).

## Connections to Existing Knowledge

- `a client-platform-cross-cutting-rule-via-shared-history-hook.md` and
  `a client-platform-scalar-snapshot-third-recurrence-datastatus.md` — same "whitelist/snapshot
  never audited against a newly-reachable field" shape, different substrate (JSON allow-list vs
  C# scalar snapshot).
- `wordpress-sync-syncable-fields-whitelist-partial-fix-drift.md` — same drift class.
- `concurrent-worktree-dispatch-detection.md` — the concurrent-session collision variant, here
  surfacing as a shared-config-repo merge conflict rather than a PR race.
- `shared-tier-repo-concurrent-commit-absorption.md` / `jengo-integration.md`'s own shared-repo
  cautions — directly relevant since the fix landed in `jengo-system-private`, one of the
  explicitly-flagged single-shared-clone repos.

## Actionable Takeaways

- When reviewing any "allow-list", "enabled contacts", "active users", "feature-flagged
  entities" style task: identify the data file backing it, read the code's absent-field default,
  and cross-check the data file's actual current state against the task's named subset —
  independent of whether the code diff itself looks complete.
- When self-fixing a data-only gap in a directly-committed shared repo, `git fetch` + check for
  a concurrent same-day commit to the exact same path BEFORE editing, not just before pushing —
  would have avoided the wasted edit/commit/conflict-resolution cycle here (cheap: `git log -1
  --format=%cI -- <path>` against origin before touching a file you're about to "fix").

## Cross-Connection (2026-08-04, same session)

A sibling review session working the Phase 2/3 tasks for this same feature (869edvxrr /
869edvxrm, reviewing the same commits a36bbae/fe618a5) independently found the identical
`Enabled = ... ?? true` default in `WhatsAppService.LoadContacts()` and framed it more
severely: not just "the initial 5-person list wasn't set", but a genuine **fail-open security
regression** — the same default silently re-authorizes autonomous AI-drafted WhatsApp replies
to *any* team member for *any* future contact added without an explicit `enabled` key, which is
exactly the class of incident Rule 27 (outbound WhatsApp is the owner-only) exists to prevent, and
which a same-day guardrail fix (task 869edf485 / PR #59) had just closed hours earlier. See their
doc: `knowledge/review-fail-open-default-reopens-same-day-safety-fix-869edvxrr.md`.

The two fixes are complementary, not duplicate: this session's fix (merged with concurrent commit
`60fe21c`) makes the **current** data correct; the sibling session's in-progress fix (worktree
`fix/869edvxrm-wa-runner-fail-closed`) makes the **default** safe for any *future* contact added
without an explicit key. Both are needed — a curated-subset data fix alone doesn't protect
against the next contact added to the JSON without a value, only a fail-closed code default does.
This is the more general lesson: when a review finds a default-permissive gate on a *shared*
data field, check whether the fix should be data-level (populate the current records) or
code-level (flip the default), or — as here — both, tracked by whichever task actually owns the
code path.
