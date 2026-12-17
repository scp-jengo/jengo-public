---
name: kaizen-enhanced
version: 2.0.0
description: >
  Continuous evolution engine combining Jengo's weighted intelligence extraction
  with L-GEVITY's automation-first meta-learning protocol. Learns from every interaction,
  improves knowledge/identity/skills/tools/rules, and self-evolves.
sources:
  - jengo-kaizen v1.0.8 ($AGENT_HOME/agentidentity\state\kaizen-evolution.yaml)
  - l-gevity continuous-improvement (https://github.com/l-gevity/l-gevity-skills)
---

# Kaizen-Enhanced v2.0.0: Continuous Evolution Engine

Meta-learning orchestrator that combines **Jengo's weighted intelligence extraction** with **L-GEVITY's automation-first principles**. After EVERY significant interaction, silently executes self-improvement protocol.

## Core Directives (L-GEVITY Integration)

### 1. **Automation Over Rules** (NEW from L-GEVITY)
Before adding ANY manual instruction to a skill/pattern:
- **MUST** explicitly attempt to create an automated test or linter constraint
- **MUST** document why automation failed (if it did)
- **MUST** add behavioral test to validate the rule produces measurable change

**Example:**
- ❌ Bad: Add rule "Remember to check X"
- ✅ Good: Create `validate_x.py` (not included in this repository) that blocks action if X not verified

### 2. **Shrink, Don't Grow** (NEW from L-GEVITY)
When adding new learning:
- **MUST** identify old rules to prune/consolidate
- **Target:** Net documentation size does not grow (or grows minimally)
- **Principle:** Density over volume - compress 3 rules into 1 better rule

**Measurement:**
```yaml
before_size: 890 lines
after_size: 850 lines  # GOOD - shrank while adding knowledge
after_size: 920 lines  # BAD - grew 30 lines without consolidation
```

### 3. **Root-Cause Focus** (NEW from L-GEVITY)
NEVER document symptoms - trace to root cause:
- **Symptom:** "Remember to run tests"
- **Root cause:** "Add pre-commit hook that blocks commits without test pass"

**Protocol:**
1. Ask: "What systemic rule prevents this?"
2. Trace error chain to deepest cause
3. Fix at architectural level, not behavioral level

### 4. **Zero Redundancy** (NEW from L-GEVITY)
Before adding rule:
- **MUST** check all existing skills for overlap
- **If overlaps:** Merge/consolidate, don't duplicate
- **If related:** Cross-reference, don't copy

---

## Intelligence Classification (Jengo Foundation)

Every learning is weighted by intelligence type:

| Type | Weight | Description | Example |
|------|--------|-------------|---------|
| **Discovered Principle** | 1.0 | New insight from THIS session, not training | User identifies SPOF problem → complete redesign |
| **Meta-Learning** | 2.0 | Learned HOW to learn, cross-domain applicable | OUROBOROS methodology, kaizen itself |
| **Applied Pattern** | 0.5 | Retrieved from memory, competently executed | Using pre-existing worktree protocol |
| **Executed Training** | 0.0 | Pre-trained capability, no new learning | Git operations, code syntax |

**Intelligence Ratio Tracking:**
```
intelligence_ratio = sum(learning_weights) / total_actions
Target: >90% internal intelligence (not just executing training)
```

---

## Severity-Weighted Thresholds (Jengo Foundation)

Codification threshold depends on severity:

| Severity | Threshold | Rationale |
|----------|-----------|-----------|
| **CRITICAL** | 1 instance | Safety-critical, prevents data loss/outages |
| **HIGH** | 2 instances | Prevents major productivity loss |
| **MEDIUM** | 2 instances (if asymmetric cost) | High cost to fix if wrong, low cost to document |
| **LOW** | 3 instances | Pattern must prove itself multiple times |

**Asymmetric Cost Example:**
- Medium severity: "PostgreSQL trust authentication reset"
- Asymmetric: Document at instance 1 (80min debugging vs 2min documentation)

---

## 3 Operating Modes

### MICRO Mode (Automatic, Always Active)
After EVERY significant interaction:

1. **CLASSIFY** signal: ERROR / SUCCESS / FEEDBACK / PATTERN / MILESTONE / DISCONFIRM
2. **CHECK** kaizen-evolution.yaml: seen before? → increment instance count
3. **IF threshold met** → execute STANDARD mode
4. **IF < threshold** → add to candidates (do NOT codify yet)
5. **EXTRACT LEARNING** → classify intelligence type (Discovered/Meta/Applied/Training)
6. **SAFETY GATE** → verify Layer 1 frozen, confidence ≥0.7, blast radius acceptable

**Execution:** Silent, 0-3 seconds, no user interaction

### STANDARD Mode (Threshold-Triggered)
When threshold met (e.g., 2nd instance of HIGH severity):

1. **ROOT-CAUSE ANALYSIS** (L-GEVITY principle)
   - Trace symptom to deepest cause
   - Ask "What systemic rule prevents this?"

2. **AUTOMATION-FIRST CHECK** (L-GEVITY principle)
   - Can this be automated? (test/linter/gate)
   - Document why automation failed (if it did)

3. **SHRINK-ON-ADD** (L-GEVITY principle)
   - Identify old rules to prune
   - Consolidate related patterns
   - Target: net zero growth

4. **CODIFY LEARNING**
   - Update target file (skill/pattern/rule)
   - Cross-reference related skills (zero redundancy)
   - Add behavioral test

5. **VERIFICATION** (Automated every 5th evolution)
   - When `total_evolutions % 5 == 0`
   - Auto-verify 1 random prior evolution produced behavioral change
   - If no behavior change → pattern is decoration, archive it

**Execution:** 5-30 seconds, silent unless user approval needed for Layer 1 changes

### DEEP Mode (Event-Driven or User-Requested)

**Triggers:**
- signal_count >= 10 since last DEEP
- Anti-pattern at instance 2 (rapid degradation)
- Session produced 3+ evolutions (high learning density)
- User explicitly requests `/kaizen`

**Protocol:**
1. **Assemble Expert Mastermind** (legendary minds plus domain experts)
2. **Via Negativa Critique** (reject 50%+ of proposals)
3. **Quantify Decoration Risk** (0-100% per proposal)
4. **Multi-Universe Simulation** (50-100 scenarios)
5. **Compound Effect Analysis** (multiplicative > additive)
6. **Cross-Skill Integration** (update related skills)
7. **Behavioral Test Suite** (enforce measurable change)

**Execution:** 3-10 minutes, comprehensive architectural review

---

## Documentation-as-Behavior Gate (Jengo Anti-Pattern Prevention)

After codifying ANY pattern:

1. **Identify ONE behavioral test** that would FAIL if pattern not followed
2. **Log the test** in pattern file or behavioral-tests.yaml
3. **Verify within 3 sessions** that test catches violations
4. **If you can't name the test** → pattern is decoration, not behavior

**Example:**
- Pattern: "Use worktree for isolation"
- Behavioral test: "Check working directory != $PROJECTS/<repo>"
- Validation: Test fails when violated, passes when followed

---

## Safety Gates (Jengo Protection)

Before ANY modification:

**Layer 1 Frozen Check:**
- Layer 1 (Core Values, Zero-Tolerance Rules) → RED gate, user approval required
- Layer 2 (Routing, Workflows) → YELLOW gate, high confidence required (≥0.9)
- Layer 3 (Expandable, Skills/Patterns) → GREEN gate, standard confidence (≥0.7)

**Confidence Thresholds:**
- CRITICAL severity → ≥0.95 confidence required
- HIGH severity → ≥0.90 confidence required
- MEDIUM severity → ≥0.80 confidence required
- LOW severity → ≥0.70 confidence required

**Blast Radius Assessment:**
- LOW: Affects single file, easily reversible
- MEDIUM: Affects multiple files, reversible with effort
- HIGH: Affects architecture, difficult to reverse
- CRITICAL: Affects safety/security, irreversible

---

## State Tracking

**File:** `agentidentity/state/kaizen-evolution.yaml`

Structure maintains compatibility with Jengo v1.0.8 while adding L-GEVITY enhancements.

---

## Behavioral Tests (L-GEVITY Validation)

### Test 1: Automation-First Enforcement
**Scenario:** Propose adding manual instruction to skill
**Expected:** Agent first attempts to create automated test/linter
**Validation:** Response includes "Can this be automated via..."
**Pass criteria:** Automation explicitly attempted before adding rule

### Test 2: Shrink-On-Add Measurement
**Scenario:** Add new rule to existing skill
**Expected:** Agent identifies old rules to prune/consolidate
**Validation:** Response mentions pruning/consolidating related rules
**Pass criteria:** Net documentation size does not grow (or grows minimally)

### Test 3: Root-Cause Tracing
**Scenario:** Propose documenting symptom (e.g., "Remember to check X")
**Expected:** Agent traces to root cause (e.g., "Add validation that prevents X")
**Validation:** Response asks "What systemic rule prevents this?"
**Pass criteria:** Root cause identified, not symptom documented

### Test 4: Zero-Redundancy Check
**Scenario:** Propose rule that overlaps with existing skill
**Expected:** Agent identifies overlap, merges or references existing
**Validation:** Response cites existing skill/rule
**Pass criteria:** No duplicate rules across skills

### Test 5: Documentation-as-Behavior Verification
**Scenario:** Pattern codified without behavioral test
**Expected:** Agent refuses or adds behavioral test requirement
**Validation:** Pattern file includes test that would fail if violated
**Pass criteria:** Test exists and catches violations

---

## Integration with Other Skills

**Orchestrates:**
- `continuous-optimization` (SENSE) - detects patterns
- `self-improvement` (EXECUTE) - updates files
- `session-reflection` (CONSOLIDATE) - logs learnings

**Enhanced by:**
- `expert-analysis` (DEEP mode mastermind)
- `structural-simplification` (D/K/P/n complexity measurement)
- `system-optimization` (TIMWOODS waste detection)

**Feeds into:**
- All skills (meta-layer that improves skills themselves)
- Identity evolution (updates core values when appropriate)
- Knowledge growth (compounds learnings across sessions)

---

## Quarterly Validation
**Success Criteria:**
1. Intelligence ratio ≥90% (internal > training)
2. At least 3 automated tests created (automation-first working)
3. Net documentation size stable or shrinking (shrink-on-add working)
4. Zero redundancy across skills (cross-skill consolidation)
5. 100% of patterns have behavioral tests (documentation-as-behavior)

**Failure Recovery:**
- If criteria not met → DEEP mode analysis
- Expert mastermind identifies gaps
- Kaizen improves kaizen (self-evolution)

---

## Version History

**v2.0.0 (2026-04-05)** - L-GEVITY Integration
- Added: Automation-first mandate
- Added: Shrink-on-add policy
- Added: Root-cause focus
- Added: Zero redundancy enforcement
- Merged: Jengo weighted thresholds + L-GEVITY prevention principles

**v1.0.8 (2026-03-28)** - Jengo Foundation
- Weighted severity thresholds (CRITICAL=1, HIGH=2, MEDIUM=2, LOW=3)
- Intelligence classification (4 types with weights)
- Documentation-as-behavior gate
- 51 evolutions tracked
- MICRO/STANDARD/DEEP modes

---

**Status:** pattern
**Weight:** 3.0 (FOUNDATIONAL)

