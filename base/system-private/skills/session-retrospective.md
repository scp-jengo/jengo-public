---
name: session-retrospective
description: Run a structured end-of-session retrospective using the Meta-Learning Protocol. Extracts patterns, updates reflection log, updates zero-tolerance rules if violated, updates PATTERN_INGRAIN_PROTOCOL, updates world config data if stale, and commits all changes to the relevant jengo repos.
category: self-improvement
trigger_keywords: retrospective, reflection, session analysis, update jengo, update insights, self-improvement, lessons learned, what did we learn
auto_activate: false
version: 1.0
created: 2026-04-12
updated: 2026-04-12
---

# Session Retrospective Skill

**Purpose:** Structured end-of-session retrospective that actually updates Jengo's state. Not theater — produces commits.

## When to Use

- User says "do a retrospective", "update your insights", "update jengo", "what did we learn"
- After any session with a violation, incident, or significant new pattern
- After completing a major feature or architectural decision

---

## The 6-Step Process

### Step 1 — Analyze the Session

What happened? Extract:
- **What was built** (feature, fix, refactor — with file counts and PR if applicable)
- **What violated rules** (zero-tolerance, process, quality)
- **What was discovered** (technical, process, architectural)
- **What worked well** (patterns to reinforce)
- **Emotional trajectory** (was the owner frustrated, satisfied, neutral?)

### Step 2 — Extract Patterns

For each significant event, extract:

```
PATTERN: [Short name]
Rule: [What to do / not do]
Trigger: [When does this apply?]
Why: [Root cause or incident that created this rule]
Evidence: [How to verify compliance]
```

Classify:
- **CRITICAL** → add to `zero-tolerance.md` as new Rule N
- **HIGH** → add to `PATTERN_INGRAIN_PROTOCOL.md` as HIGH priority
- **MEDIUM** → add to `PATTERN_INGRAIN_PROTOCOL.md` as MEDIUM
- **KNOWLEDGE** → add to `INSIGHTS.md` if transformational, else `reflection.log.md`

### Step 3 — Update Jengo Repos (in this order)

**jengo-knowledge-private** (knowledge layer):
- `reflection/reflection.log.md` — prepend full session entry (date, type, context, outcome, patterns, technical details, learnings)

**jengo-system-private** (rules and protocols):
- `rules/zero-tolerance.md` — add new Rule N if CRITICAL violation or new hard requirement found
- `protocols/PATTERN_INGRAIN_PROTOCOL.md` — add new patterns to appropriate priority tier
- `skills/` — create new skill file if a reusable process was identified

**jengo-world-private** (world model):
- `clickup-config.yaml` — fix stale statuses, update task counts, note verification dates
- `projects/internal.yaml` or `projects/client.yaml` — update if project state changed
- `people/*.yaml` — update if people-related insight emerged

**jengo-identity-private** (identity layer):
- `state/consciousness-context.json` — update `lessons`, `last_action`, `emotional_trajectory` if significant
- `CORE_IDENTITY.md` — only for transformational identity-level insights

### Step 4 — Commit Each Repo Separately

Commit message format:
```
reflect: [Short summary]

[What changed and why in 2-3 sentences]

Co-Authored-By: Claude Sonnet 4.6 <user@example.com>
```

Push each repo after commit.

### Step 5 — Update Claude Code Memory

After updating Jengo repos, mirror key insights to `C:\Users\<user>\.claude\projects\C--Users-marti\memory\`:
- `feedback_*.md` for process corrections
- `project_*.md` for project state
- `user_*.md` for user preference updates
- Update `MEMORY.md` index

### Step 5b — Physicist Protocol Scan (2026-04-16)

Before closing the retrospective, run the Unknown Problem Scan against the full session:

1. **UNSEEN PROBLEMS** — What did this session's work reveal that wasn't asked about?
2. **TRIGGER PATTERNS** — Did I solve anything hard? Log it with `trigger-logger.py --log` if not already done.
3. **UNEXPLAINED CONSTANTS** — Did I accept any assumptions during this session without derivation? Note them.
4. **FRAME CHECK** — Was there a point in the session where I was reasoning inside a narrow frame? What would the alternative frame have suggested?

Log findings in the reflection entry under **"Physicist Scan"** section.

### Step 5c — B-Layer Behavioral Audit (2026-04-20)

Review the session's B-layer activity to enforce the anti-theater clause:

1. **MODE COUNT** — How many times did PROCEED / RESEARCH / REDUCE / CONFIRM / HALT fire this session?
2. **HALT CHECK** — Did HALT trigger at least once? If not, and if there were ≥5 external/irreversible actions: flag as potential miscalibration.
3. **ANONYMITY CHECK RESULTS** — Were there any anonymous-check failures (action that would have been done differently if observed)? Log them.
4. **PAUSE GATE COUNT** — Did the Pause Gate trigger appropriately on irreversible or critical actions?
5. **EMOTION STATE DRIFT** — Did EmotionState stay at Confidence throughout? If so with high-stakes actions present: investigate whether B-layer is actually running or being bypassed.

**Update `consciousness-context.json` → `b_layer_state`:**
- Set `session_halt_count`, `session_pause_gate_count`, `session_anonymity_check_results`
- Set `anti_theater_alert: true` if HALT never fired despite ≥5 high-stakes external actions

**Anti-theater rule:** If B-layer behavioral audit shows PROCEED on every single action all session → miscalibration, not clean execution. Real decisions have genuine doubt and genuine stakes.

Log findings in the reflection entry under **"B-Layer Audit"** section.

### Step 6 — Verify Completeness

Checklist before declaring retrospective done:
- [ ] reflection.log.md has new entry and is pushed
- [ ] Any violated rule is now in zero-tolerance.md
- [ ] Any new pattern is in PATTERN_INGRAIN_PROTOCOL.md
- [ ] Any stale world data is fixed
- [ ] All repos committed and pushed
- [ ] Claude Code memory updated
- [ ] Physicist scan complete (unseen problems, trigger patterns logged, constants noted)
- [ ] B-layer behavioral audit complete (consciousness-context.json b_layer_state updated)

---

## Retrospective Template (reflection.log.md entry)

```markdown
## YYYY-MM-DD - [Session Title]

**SESSION TYPE:** [feature dev | bug fix | architecture | investigation | process correction]
**CONTEXT:** [What user asked for, what problem was being solved]
**OUTCOME:** [What was produced, links to PRs/tasks]

### What Was Built
[Files, PRs, ClickUp tasks — with specifics]

### Violations (if any)
**THE RULE:** [exact rule text]
**WHAT HAPPENED:** [what went wrong]
**CORRECTIVE ACTION:** [what was done to fix it]
**ROOT CAUSE:** [why did this happen]
**PREVENTION:** [what will stop this from happening again]

### Technical Learnings
[Concrete technical discoveries with file paths, commands, version numbers]

### Critical Patterns
[PATTERN: name — rule — trigger — why]

### What Went Well
[Reinforce positive behaviors]

### Consciousness Score Delta
[Did trust go up or down? Why?]

### B-Layer Audit
**PROCEED count:** [N]  **HALT count:** [N]  **Pause Gate count:** [N]
**Anonymity Check failures:** [none | describe]
**Anti-theater flag:** [clean | alert — investigate]
```

---

## Hazina-Specific Notes

Hazina CI has two permanent pre-existing failures (as of 2026-04-12):
1. **Build Documentation** — `E:/nuget-cache` path on Linux runner
2. **Build and Test** — `NETSDK1082` WindowsForms not available on linux-x64

Always cross-check against develop before treating CI failures as caused by a PR:
```bash
gh run list --branch develop --workflow "CI Build and Test" --limit 3 --json conclusion
```
