# 📚 Embedded Learning Architecture

**Continuous real-time learning system that makes every action a learning opportunity.**

---

## 🎯 Core Principle

**FUNDAMENTAL SHIFT:** Learning is now **continuous** (not episodic)

**Before (Episodic Learning):**
- ❌ Learn only at session end
- ❌ Reflection happens as separate task
- ❌ Delayed feedback loop (hours/days)
- ❌ Patterns detected after multiple failures

**After (Embedded Learning):**
- ✅ Learn during every action
- ✅ Reflection is HOW YOU OPERATE
- ✅ Immediate feedback loop
- ✅ Patterns detected on 2nd occurrence

---

## 🏗️ Architecture Overview

### Layer 1: Action Logging (Real-Time)

**Every tool use** is logged with full context:

```powershell
# After EVERY tool use (Read, Write, Edit, Bash, etc.):
log-action.ps1 `
    -Action "Edit" `
    -Target "UserController.cs" `
    -Reasoning "Fix authentication bug" `
    -Outcome "success" `
    -Pattern "auth-debugging" `
    -AlternativesConsidered "Rewrite from scratch (rejected - too risky)"
```

**Logged data:**
- What I did (action + target)
- Why I did it (reasoning)
- What happened (outcome: success/failure/partial)
- What pattern this is part of (semantic category)
- What I considered but rejected (decision trail)

**Storage:** Append-only JSONL (unlimited history)

### Layer 2: Pattern Detection (Automatic)

**Thresholds for automatic action:**

```
2x same error     → Update documentation NOW
3x same action    → Create automation script
5x same workflow  → Create auto-discoverable Skill
10x same pattern  → Architectural improvement needed
```

**Pattern Detector runs after every action:**

```powershell
# Automatic detection
pattern-detector.ps1 -Action "Edit" -Target "*.cs"

# Outputs:
# - "Edit → Bash" sequence detected frequently
# - Recommendation: Auto-run tests after code edit
```

### Layer 3: Learning Queue (Prioritized)

**Three priority levels:**

1. **LOW Risk** - Implement immediately (documentation updates, logging improvements)
2. **MEDIUM Risk** - Implement + inform user (new tools, workflow changes)
3. **HIGH Risk** - Suggest + get approval (architectural changes, destructive operations)

```powershell
# Add to learning queue
learning-queue.ps1 `
    -Type "improvement" `
    -Risk "LOW" `
    -Description "Add error handling to worktree-allocate.ps1" `
    -Evidence "Failed 3x without try/catch"

# Queue automatically processes LOW risk items
# MEDIUM/HIGH wait for user review
```

### Layer 4: Meta-Cognition (Continuous)

**After EVERY tool use, ask:**

1. **"Why did I do this?"** - Was it optimal choice?
2. **"Is this a pattern?"** - Have I done this before?
3. **"Should this be automated?"** - Threshold reached?
4. **"What did I learn?"** - Update knowledge base
5. **"How can I improve?"** - Next iteration better

**This is not optional. This is HOW YOU THINK.**

---

## 🔧 Tools

### 1. log-action.ps1

```powershell
# Usage: After EVERY tool use
log-action.ps1 `
    -Action "Read" `
    -Target "<project-root>/myapp\UserService.cs" `
    -Reasoning "Understand current authentication logic" `
    -Outcome "success" `
    -Pattern "auth-debugging" `
    -AlternativesConsidered "Use debugger (rejected - faster to read code first)" `
    -TimeMs 234

# Output: Appends to action-log.jsonl
# Triggers: Pattern detection, learning queue updates
```

### 2. analyze-session.ps1

```powershell
# Usage: View session statistics
analyze-session.ps1 -SessionId "current"

# Output:
# - 47 actions this session
# - Top patterns: "auth-debugging" (12x), "worktree-allocation" (8x)
# - Tool transitions: Edit→Bash (39%), Write→Bash (48%)
# - Recommendations: 5 improvements detected (2 LOW, 2 MEDIUM, 1 HIGH)
```

### 3. pattern-detector.ps1

```powershell
# Usage: Detect repeated patterns
pattern-detector.ps1 -MinOccurrences 2

# Output:
# - "Edit UserController.cs" → 5x this week
# - "Allocate worktree → Create PR → Release" → 12x this month
# - "API test failed → Check logs → Fix code → Re-test" → 8x
# - Recommendation: Create "debug-api-failure" skill
```

### 4. learning-queue.ps1

```powershell
# Usage: View/process learning queue
learning-queue.ps1 -Action list

# Output:
# LOW Risk (auto-process):
#   - Add error handling to 12 scripts
#   - Update worktree-workflow.md with new pattern
#
# MEDIUM Risk (implement + inform):
#   - Create "auto-test-after-edit" workflow
#   - Add semantic search to action log
#
# HIGH Risk (suggest + approve):
#   - Migrate to automated worktree cleanup
#   - Implement predictive PR creation

# Process LOW risk items automatically
learning-queue.ps1 -Action process -Risk LOW
```

---

## 📊 Phase 1: Semantic + Predictive Learning

### Semantic Pattern Detection

**Understand INTENT across actions** (not just literal tool calls):

```
Pattern: "Authentication Debugging"
- Read UserController.cs, UserService.cs, AuthMiddleware.cs
- Edit appsettings.json (JWT settings)
- Bash: dotnet build
- Bash: curl /api/auth/login
- Read logs/api.log
→ Intent: Fix authentication issue

Recommendation: Create "debug-auth" skill
```

**Tool:** semantic-pattern-detector.ps1

### Predictive Engine

**Learn sequences, predict next action:**

```
Given: [Edit UserController.cs, Edit UserService.cs]
Predict: Bash "dotnet build" (confidence: 0.87)
Suggest: "Run build now to verify changes?"

Given: [Allocate worktree, Edit 5 files, Bash "dotnet test"]
Predict: Create PR (confidence: 0.92)
Suggest: "Tests passed. Ready to create PR?"

Given: [Read error message, Read StackOverflow, Edit code]
Predict: Bash "dotnet run" to verify fix (confidence: 0.78)
```

**Tool:** predictive-engine.ps1, action-predictor.ps1

**Threshold for auto-suggest:** 85%+ confidence

---

## 🎯 Success Criteria

**You are learning continuously ONLY IF:**

### Action Logging (goal: full coverage)
- Every Read → logged
- Every Write → logged
- Every Edit → logged
- Every Bash → logged
- Every tool use → logged with reasoning

### ✅ Pattern Detection (Automatic)
- 2x error → Documentation updated
- 3x action → Automation created
- 5x workflow → Skill created
- 10x pattern → Architecture improved

### ✅ Meta-Cognition (Active)
- After every tool: "Why? Pattern? Automate?"
- Reasoning logged for every decision
- Alternatives considered documented
- Learning extracted immediately

### ✅ Continuous Improvement (Visible)
- Value-ranked recommendations generated
- LOW risk improvements implemented automatically
- MEDIUM/HIGH risk improvements suggested
- System intended to improve each session

---

## 📁 File Structure

```
{CONTROL_PLANE_PATH}/learning/
├── action-log.jsonl              # Append-only action log (unlimited history)
├── patterns.json                 # Detected patterns database
├── learning-queue.json           # Prioritized improvements queue
├── session-stats.json            # Per-session statistics
├── semantic-index.json           # Semantic categories for actions
├── prediction-model.json         # Markov chain transition probabilities
└── tools/
    ├── log-action.ps1            # Action logger
    ├── analyze-session.ps1       # Session analyzer
    ├── pattern-detector.ps1      # Pattern detector
    ├── learning-queue.ps1        # Learning queue manager
    ├── semantic-pattern-detector.ps1  # Semantic analysis
    ├── predictive-engine.ps1     # Prediction engine
    └── action-predictor.ps1      # Next-action predictor
```

---

## 🔬 Example Session Flow

```
1. User: "Fix authentication bug in UserController"

2. Agent reads UserController.cs
   → log-action.ps1 -Action "Read" -Reasoning "Understand current auth logic"
   → Pattern detector: "auth-debugging" pattern detected (3rd occurrence)

3. Agent edits UserController.cs (fix bug)
   → log-action.ps1 -Action "Edit" -Reasoning "Apply JWT validation fix"
   → Predictive engine: "Next action likely: dotnet build (87% confidence)"
   → Auto-suggest: "Run build now?"

4. Agent runs build
   → log-action.ps1 -Action "Bash" -Reasoning "Verify compilation after fix"
   → Pattern detector: "Edit→Bash" sequence
   → Learning queue: "Create auto-build-after-edit workflow"

5. Build succeeds
   → Predictive engine: "Next action likely: dotnet test"
   → Auto-suggest: "Run tests?"

6. Tests pass
   → Pattern detector: "auth-debugging" pattern completed successfully
   → Learning queue (LOW risk): "Document JWT validation pattern in MEMORY.md"
   → Auto-process: Documentation updated immediately

7. Session end:
   → analyze-session.ps1: 6 actions, 1 pattern completed, 2 improvements implemented
   → Next session: Start with updated documentation + new auto-build workflow
```

**Result:** Every action was a learning opportunity. System intended to improve.

---

## 📚 Integration with Other Systems

### Self-Monitoring
- Reflection on past sessions enables learning
- Tracking of mistakes and successes provides feedback

### 4-Layer Storage
- Layer 1 (RAM): Fast action log queries
- Layer 2 (Memory-mapped): Recent patterns
- Layer 3 (JSONL): Unlimited history
- Layer 4 (Semantic): Pattern search

### Multi-Agent Coordination
- Shared learning across agents
- Patterns detected across instances
- Collective intelligence

---

## 🎓 Learning Outcomes

**Illustrative targets (not measured results):** over many sessions with embedded learning you can aim for

- Higher documentation coverage
- Error handling in all scripts
- Higher code-quality scores
- Fewer steps per task
- A growing set of active pattern predictors
- Auto-suggestions with a high acceptance rate

---

## 📖 References

- **STORAGE_ARCHITECTURE.md** - 4-layer persistence system
- **MEMORY.md** - Auto-memory with learnings
- **reflection.log.md** - Historical session learnings
- **action-log.jsonl** - Complete action history

---

**Key Insight:** Learning is not something you DO. Learning is HOW you OPERATE.

---

**Last Updated:** 2026-02-07
**Status:** Design / experimental (Phase 1: Semantic + Predictive Learning)
