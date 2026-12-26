# Skill: orchestration-patterns

Proven multi-agent handoff patterns, translated from a tmux-based multi-pane workflow tool into
Jengo's own primitives: the `Agent` tool, the worktree pool, jengo-agi dispatch, and shared
markdown handoff files. Four patterns, each naming which primitive replaces its tmux equivalent
and when it earns its overhead over a single agent doing the whole task serially.

Source note: the original ECC reference material for this skill (`E:\...\ecc-analysis\skills\dmux-workflows\`,
a `proposals/2026-09-ecc-integration/PROPOSAL.md`) is not reachable from this dev server — no `E:`
drive, no such `proposals/` folder in any `jengo-*` repo (confirmed, same gap hit on sibling tasks
1959/1961/1962). This skill is written from the task's own description of the four patterns rather
than the ECC original. If the owner provides the real source later, reconcile against it then — don't
treat this version as final just because it shipped first.

## When to use

- The task decomposes into genuinely independent-enough roles or pieces (different mental model,
  different tool needs, or a disjoint write surface) where separating them buys something real:
  freed context, true parallelism, or an independent perspective that wouldn't survive being
  inlined into one continuous train of thought.
- **Default to a single agent.** These patterns add coordination overhead (handoff files, worktree
  allocation, merge/reconciliation steps) that a well-scoped single `Agent` call doesn't pay. Reach
  for a pattern below only when the decomposition is real, not just "this touches several files."

## Jengo primitives (what replaces the tmux panes)

| tmux-era primitive | Jengo primitive |
|---|---|
| A pane running an attended agent | `Agent` tool call (foreground or background) |
| A pane `cd`'d into its own checkout | A worktree from the worktree pool (`jengo-registry-machine/worktrees.pool.md`) |
| A long-running dispatched session outside the current terminal | jengo-agi dispatch (`AgentCoordinator` — TODO/REVIEW/BACKLOG/watchdog prompts against a tracked task) |
| A shared scratch file panes poll/tail | A structured markdown handoff file (format below) |
| `tmux` pane-to-pane messaging | There is no live inter-agent channel — `Agent`-tool subagents share nothing but their final report text; a handoff file is the only durable channel between two subagents, or between a subagent and a jengo-agi-dispatched session |

**Headless/orchestration sessions:** never spawn a subagent with `run_in_background: true` — a
`--print` session that backgrounds work gets killed waiting and reports false success. Patterns
below that call for a background watcher use the `Bash`/`Monitor` pairing instead, which is exempt
(it's a process, not a subagent) — see Pattern 2.

## Handoff file format — `jengo.handoff.v1`

A shared file one lane writes and another reads. Lives inside the worktree it concerns (delete it
before the final commit unless it doubles as durable documentation worth keeping).

```markdown
---
handoff: jengo.handoff.v1
from_lane: research          # the lane that wrote this file
to_lane: implementer         # the lane meant to consume it
task_id: 1960                # ClickUp/JengoWork task ID, or null
repo: jengo-system-private
created: 2026-09-07T12:00:00Z
status: ready                 # draft | ready | consumed | superseded
write_surface:                # paths this lane touched or will touch — feeds the lane-matrix rule
  - jengo-system-private/skills/orchestration-patterns.md
---

## Goal
One sentence: what the next lane needs to accomplish.

## Findings
What was discovered — file:line citations, confirmed facts, dead ends already ruled out.
Don't make the next lane re-derive anything already answered here.

## Recommendation
The concrete next action, stated as a decision — not a menu of options the next lane has to
re-evaluate from scratch.

## Open questions
Anything the next lane must resolve itself or escalate to a human — don't silently guess past
a real unknown.

## Handback
Where the next lane should write its own result, and what this file's `status` becomes once
consumed (usually `consumed`, with a one-line "Consumed by <lane>, <timestamp>" note appended).
```

`status` values: `draft` (still being written, not safe to read yet) — `ready` (safe to consume) —
`consumed` (already acted on; append, don't overwrite, if the next lane needs to leave a trace) —
`superseded` (a later handoff replaced this one; don't act on it).

## Lane-matrix rule

Before running two lanes concurrently — two `Agent` calls batched in one message, or a subagent
running alongside the main session's own edits — name each lane's **write surface**: the exact
file paths, directories, or external resources it will write to.

**Two lanes may run concurrently only if their write surfaces are disjoint.** If they overlap even
partially (both append to the same handoff/progress file, both edit the same module), run them
sequentially instead, or split the overlapping surface out into its own single-owner lane.

Read-only lanes (an `Explore` research pass, a reviewer that only reads and reports) have an empty
write surface and can always run alongside anything — the matrix only constrains writers. A
worktree-per-subagent (Pattern 4) satisfies the rule for free, since "everything inside worktree A"
and "everything inside worktree B" never overlap; two subagents sharing one worktree (Patterns 2
and 3) have no such filesystem boundary, so their write surfaces must be named explicitly and kept
disjoint by convention, not by the filesystem. This is the deliberate, in-session version of what
`protocols/WORKTREE_CONCURRENT_WRITE_DETECTION.md` polices reactively across unrelated task
dispatches — use that protocol's mtime-diff technique if you suspect a lane boundary was violated
after the fact.

---

## Pattern 1 — research-then-implement handoff via shared file

**When to use vs. a single agent:** the research phase would blow the implementer's context budget
if inlined (a broad codebase survey, reading many files to find one relevant fact), or research and
implementation call for different tool access (a read-only `Explore` pass vs. an `Edit`/`Write`-heavy
implementer). Skip this for anything answerable with 1-3 `Grep` calls yourself — spawning a subagent
for a single grep is pure overhead.

**Primitive:** `Agent` with `subagent_type: Explore` (or `general-purpose` for a broader research
need) as the research lane. In a headless/orchestration session run it in the foreground (per the
no-background rule above); in an interactive session it can run in the background while you keep
working. The research lane's write surface is the handoff file only.

**Recipe:**
1. Research lane investigates, writes findings to `<worktree>/HANDOFF-research.md` in the
   `jengo.handoff.v1` format, `status: ready`.
2. Implementer (same session continuing, or a second `Agent` call handed the file path) reads
   *that file*, not the research lane's internal transcript — it never sees that anyway, only the
   final compressed report. A fact the implementer needs but the handoff doesn't contain is a sign
   the research lane under-scoped, not something to silently guess around.
3. On completion, the implementer appends a `Consumed by implementer, <timestamp>` line, sets
   `status: consumed`, and deletes the file before the final commit unless it's worth keeping as
   documentation.

## Pattern 2 — test-watcher + fixer pair

**When to use vs. a single agent:** a genuinely iterative red-green loop where a large or slow
suite makes manual re-run-and-reread cycles expensive. Not worth it for a 2-second unit test you
can just glance at.

**Primitive:** `Bash`/`PowerShell` with `run_in_background: true` running the test/build command,
paired with the `Monitor` tool streaming its output back as it changes — this pairing *is* the
watcher; no subagent is needed for pure observation. The fixer role is the main session itself (or
a second `Agent` call for a long soak), reading each `Monitor` event and patching between runs.
jengo-agi's own watchdog dispatch (`BuildWatchdogPrompt`) is the cross-session, heavier-weight
version of the same idea — reach for it instead of an in-session watcher when what's being watched
is a live task/PR pipeline rather than a local build.

**Recipe:**
1. Launch the test/build command in the background; attach `Monitor`.
2. On each failure event, read the specific assertion, patch the offending file, relaunch.
3. Never run a second concurrent fixer against the same output. The lane matrix here is trivial by
   construction — one writer (the fixer), one reader (`Monitor`) — precisely because there is only
   ever one fixer. Two fixers racing to patch the same test file is the exact failure this pattern
   exists to avoid; don't parallelize the fixer role itself.

## Pattern 3 — parallel review perspectives merged into one verdict

**When to use vs. a single agent:** a diff touches concerns that genuinely benefit from separate,
non-anchoring mental models (correctness, security, simplification/reuse, test-coverage gaps) on a
high-stakes change. Skip it for a small/low-risk diff — one pass covering every dimension is
cheaper and just as effective; this mirrors the same bar `skills/santa-review.md` already sets for
"adversarial dual review, context-isolated" in the Phase 5 gate.

**Primitive:** multiple `Agent` calls sent in **one message** — true parallel dispatch, not
sequential — each given the same diff/PR but only its own review lens, with no visibility into the
others' prompts or findings. The merge step is its own lane (write surface: the final verdict only)
and must wait for every review lane to finish, since it reads all of them.

**Recipe:**
1. Pick N independent review lenses (e.g. correctness, security, simplification, test-coverage) —
   the same dimension model `/code-review` already uses.
2. Spawn N `Agent` calls in one message, each prompted with the diff and *only* its own lens —
   leaking other lenses into one prompt defeats the independence the pattern exists for.
3. Merge: use `ReportFindings` if this session is itself running a review workflow, or write a
   short merged verdict by hand — dedupe overlapping findings (keep the more severe framing when
   two lenses catch the same bug from different angles), drop anything a verify pass would leave
   at PLAUSIBLE-but-unconfirmed unless it's cheap to check.
4. For genuinely heavy cross-cutting review the user has explicitly opted into (`ultracode`, or an
   explicit ask for multi-agent orchestration), the `Workflow` tool's own pipeline pattern (review →
   verify, each dimension verifying as soon as its own review completes) is the maximum-strength
   version of this same pattern — don't reach for it uninvited; it requires explicit opt-in per the
   `Workflow` tool's own gating rule.

## Pattern 4 — multi-file feature, one worktree per subagent

**When to use vs. a single agent:** the feature decomposes into pieces with a genuinely disjoint
write surface (e.g. a backend endpoint + a frontend component + a migration, each independently
testable) AND the pieces are big enough that serial implementation would be slow. Most tasks that
merely *touch* several files are still faster and safer as one continuous agent, which can hold the
whole feature's shape in mind — reserve this pattern for when that shape is already cleanly
separable.

**Primitive:** the worktree pool, one full `git worktree add` per subagent, each off the same base
branch. Never let two subagents edit the same worktree. This is the deliberate, planned version of
what `protocols/WORKTREE_CONCURRENT_WRITE_DETECTION.md` exists to catch as an accidental collision.
Because each subagent's write surface is trivially disjoint (its own worktree), the lane matrix is
easy to satisfy here — the hard part is reconciliation once every subagent finishes.

**Recipe:**
1. Write the file/module split down explicitly *before* spawning anything — this list of pieces
   **is** the lane matrix for this pattern.
2. Allocate N worktrees (`worktrees.pool.md`), each its own branch off the same base.
3. Spawn N `Agent` calls in one message (or N separate jengo-agi dispatches if the pieces are big
   enough to be their own tracked tasks — see `jengo-registry-machine/pr-dependencies.md` for
   cross-repo/cross-PR ordering), each scoped to exactly one worktree, explicitly told not to touch
   files outside its own named piece.
4. Reconcile: merge branches into one integration branch (or stack PRs per `pr-dependencies.md` if
   they stay separate), then run the **full** test suite once combined — every piece passing its
   own tests separately does not prove the seams (a shared interface one piece assumes and another
   defines) actually hold.
5. Ship one PR (or a small number of dependency-ordered PRs) — never N independent PRs racing each
   other into `develop`, which reintroduces exactly the merge-conflict risk this pattern exists to
   avoid by separating write surfaces in the first place.

## See also

- `protocols/WORKTREE_CONCURRENT_WRITE_DETECTION.md` — the reactive, cross-task-dispatch version of
  the lane-matrix idea in Pattern 4; use its mtime-diff technique if you suspect a lane boundary
  was violated after the fact.
- `tools/PARALLEL_AGENT_COORDINATION_QUICKSTART.md` — a different layer of the same problem: many
  *unrelated* Claude instances on this one machine contending for the worktree pool itself, not a
  single task's own deliberately-spawned subagents.
- `skills/santa-review.md` — the existing adversarial dual-review pattern this skill's Pattern 3
  generalizes to N lenses.
- `skills/worktree-cleanup.md` — release worktrees Pattern 4 allocates once their branches are
  merged or abandoned.
