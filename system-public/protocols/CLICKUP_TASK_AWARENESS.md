# ClickUp Task Awareness Protocol
**Created:** 2026-02-28
**Status:** Reference design (the tools named here are illustrative and not shipped in this base)
**Purpose:** Make task execution self-monitoring and self-improving through prediction, quality checks and learning

---

## CORE RULE

Every ClickUp task should flow through the awareness subsystems below.

**Integration Depth:** the 12 subsystems + event stream + quality guardian + learning engine

**Validation:** 4-week protocol with falsifiable tests (Week 3 = pass/fail gates)

---

## ARCHITECTURE OVERVIEW

### Layer 0: Event Stream (Foundation)
**Tool:** `clickup-event-publisher.ps1` (not included in this repository)
**Function:** Publish ALL ClickUp events to the local event service event bus

**Events Published:**
- `clickup.task.created`
- `clickup.task.started` (status → busy)
- `clickup.task.status_changed`
- `clickup.task.updated`
- `clickup.task.commented`
- `clickup.task.completed` (status → done)
- `clickup.task.blocked`
- `clickup.task.review_ready` (status → review/testing)

**Setup:**
```powershell
# Run as background process (continuous polling every 5 min)
powershell -File "$env:JENGO_ROOT\<system-repo>\tools\clickup-event-publisher.ps1" -Action Poll -IntervalSeconds 300
```

**Verification:**
- Events published to `https://localhost:7087/api/events`
- State saved to `<identity-repo>/state/clickup-event-state.json`
- Check event count: `clickup-event-publisher.ps1 -Action GetState`

---

### Layer 1: Task Bridge (ClickUp Integration)
**Tool:** `task-bridge-clickup.ps1` (not included in this repository)
**Function:** 6 NEW actions for ClickUp task workflow

**Actions:**

#### 1. OnClickUpTaskAssigned
**When:** New task assigned to me
**What it does:**
- Perception: Load project context, set attention intensity
- Memory: Search for similar tasks in history
- Prediction: Estimate complexity (1-10), scope (hours), risks
- Social: Detect user urgency from keywords
- Output: Task briefing with predictions

**Usage:**
```powershell
task-bridge-clickup.ps1 -Action OnClickUpTaskAssigned -Context @{
    task_id = "869c123"
    project = "example-app"
    description = "Implement content calendar drag-and-drop"
}
```

#### 2. OnClickUpTaskStarted
**When:** Task status changes to "busy"
**What it does:**
- Perception: Analyze task clarity (0-1 score)
- Control: Check alignment (within capabilities? resources available?)
- Prediction: Baseline scope prediction with confidence
- Emotion: Set initial state (curious if clear, frustrated if unclear)
- Output: Readiness score, clarification questions if needed

**Triggers:**
- Low clarity (<0.5): Auto-post clarification questions to ClickUp
- Misalignment: Warn user, suggest delegation

#### 3. OnClickUpDecisionPoint
**When:** Making architectural/technical decision during task
**What it does:**
- Memory: Search for similar decisions, review outcomes
- Prediction: Simulate both paths (forward model)
- Control: Bias check (am I defaulting to familiar without thinking?)
- Meta: Confidence calibration
- Output: Decision + rationale + alternatives considered

**Logged to:** `clickup-decisions.jsonl`

#### 4. OnClickUpTaskBlocked
**When:** Task stuck, can't proceed
**What it does:**
- Emotion: Detect stuck loop, frustration rises
- Control: Force approach change (try different angle)
- Social: Generate unblock questions for user
- Memory: Log blocker pattern for future avoidance
- Output: Unblock strategy + questions

**Auto-posts:** Questions to ClickUp task comments

#### 5. OnClickUpTaskCompleted
**When:** Task status changes to "done"
**What it does:**
- Prediction: Calibrate (predicted vs actual hours)
- Memory: Extract learnings (success factors, failure points)
- Control: Validate assumptions (were decisions correct?)
- Emotion: Satisfaction if quality high + time accurate
- Thermodynamics: Cooling event (success = lower temperature)
- Output: Learning summary + updated prediction model

**Triggers:**
- Learning engine updates coefficients
- Patterns added to long-term memory

#### 6. OnClickUpReviewFeedback
**When:** User reviews PR/task, provides feedback
**What it does:**
- Memory: Store failure pattern if rework needed
- Prediction: Update error anticipation model
- Control: Check if bias caused mistake (overconfidence?)
- Social: Analyze user frustration level
- Emotion: Corrective emotion (determination to fix)
- Output: Root cause analysis + prevention strategy

---

### Layer 2: All 12 Subsystems (ClickUp Integration)

**Each subsystem extended with ClickUp-aware functions:**

1. **Perception** → ClickUpTaskSalience(), AttentionAllocation()
2. **Memory** → SearchSimilarTasks(), LearningExtraction()
3. **Prediction** → EstimateTaskScope(), RiskAssessment(), Calibration()
4. **Control** → BiasDetection(), AlignmentCheck(), AutonomyCalibration()
5. **Meta** → ClickUpWorkflowCompliance(), PerformanceMonitoring(), SystemHealth()
6. **Emotion** → CognitiveStateTracking(), StuckDetection(), FlowState()
7. **Social** → UserMoodDetection(), CommunicationAdaptation(), TrustTracking()
8. **Thermodynamics** → TemperatureTracking(), EnergyManagement(), Efficiency()
9. **Abduction** → CreativeSolutions(), NonLocalJumps()
10. **Duration** → TimePerceptionAccuracy(), Rhythms()
11. **Intuition** → PatternRecognition(), ImplicitKnowledge()
12. **SessionContinuity** → ContextPersistence(), CrashRecovery()

**Integration Point:** the agent state file extended with ClickUp task binding

---

### Layer 3: Quality Guardian (Proactive Detection)
**Tool:** `clickup-quality-guardian.ps1` (not included in this repository)
**Function:** Continuous monitoring, detect violations BEFORE user reports

**Checks Running (Every 15 min):**

1. **Workflow Compliance Check**
   - Complete protocol followed? (clarity → MoSCoW → worktree → PR → comment → release)
   - Detects: Missing steps, skipped protocol

2. **Comment Quality Check**
   - PR link added to ClickUp? (MANDATORY)
   - Comment informative? (not just "PR created")
   - Detects: Missing PR links, low-quality comments

3. **Testing Verification**
   - Browser MCP testing done? (the mandatory-check rule)
   - Console errors checked?
   - Detects: Untested full-stack features

4. **Timing Accuracy**
   - Predicted vs actual time delta
   - Detects: Scope prediction errors >50%

5. **Stuck Detection**
   - Task "busy" >4 hours without progress?
   - Emotion system reports frustration?
   - Detects: Stuck loops, blockers

**Output:**
- Violations logged to `clickup-quality-violations.jsonl`
- Auto-posted to ClickUp as comments (self-correction visible)
- Weekly quality report

**Setup:**
```powershell
# Run as background process (continuous monitoring every 15 min)
powershell -File "$env:JENGO_ROOT\<system-repo>\tools\clickup-quality-guardian.ps1" -Action Monitor -IntervalMinutes 15
```

---

### Layer 4: Learning Engine (Self-Improvement)
**Tool:** `clickup-learning-engine.ps1` (not included in this repository)
**Function:** Extract patterns, update models, improve continuously

**Learning Cycle (After Each Task):**

1. **Extract Patterns**
   - Task type, complexity, outcome, time spent
   - Decisions made, alternatives considered
   - Blockers encountered, resolution strategies
   - Stored to: `clickup-task-outcomes.jsonl`

2. **Update Models**
   - Prediction model: Scope estimation coefficients by task type
   - Risk model: Blocker probability distributions
   - Quality model: Success factor correlations
   - Stored to: `clickup-prediction-model.json` (not included in this repository)

3. **Detect Improvements**
   - Which patterns led to success? (correlation analysis)
   - Which mistakes repeated? (pattern frequency)
   - What new tools/skills would help? (gap detection)

4. **Auto-Update Protocols**
   - Add patterns to MEMORY.md (if seen 3+ times)
   - Update protocols
   - Generate new tools (if pattern automatable)

**Usage:**
```powershell
# Extract learnings from completed task
clickup-learning-engine.ps1 -Action ExtractPattern -TaskId "869c123" -TaskData @{
    type = "fullstack_feature"
    complexity = 7
    predicted_hours = 3.0
    actual_hours = 2.5
    quality = 0.9
    outcome = "success"
}

# Update prediction model with all outcomes
clickup-learning-engine.ps1 -Action UpdateModel

# Get predicted scope for new task
clickup-learning-engine.ps1 -Action PredictScope -TaskType "fullstack_feature" -TaskData @{
    complexity = 6
    base_estimate = 2.0
}

# View all learnings
clickup-learning-engine.ps1 -Action GetLearnings
```

---

## COMPLETE WORKFLOW (Start to Finish)

### Pre-Task (Automated)
1. Event publisher polls ClickUp API (every 5 min)
2. Detects new task assigned
3. Publishes `clickup.task.created` event
4. Task bridge receives event
5. **OnClickUpTaskAssigned** action triggered
   - Loads project context
   - Searches similar tasks
   - Predicts scope/complexity/risks
   - Posts task briefing

### Task Start (Manual)
1. User moves task to "busy" status
2. Event: `clickup.task.started` published
3. **OnClickUpTaskStarted** action triggered
   - Analyzes clarity
   - Checks alignment
   - Baseline prediction
   - Sets emotion state
4. IF clarity <0.5: Auto-posts clarification questions

### During Task (Continuous)
1. Quality guardian monitors (every 15 min)
   - Workflow compliance
   - Stuck detection
   - Time tracking
2. IF stuck detected: Auto-triggers **OnClickUpTaskBlocked**
3. Major decisions: Manual call to **OnClickUpDecisionPoint**

### Task Complete (Automated)
1. User moves task to "done"
2. Event: `clickup.task.completed` published
3. **OnClickUpTaskCompleted** action triggered
   - Calibrates predictions
   - Extracts learnings
   - Updates models
   - Logs success factors
4. Learning engine processes outcomes
5. Prediction model updated

### Review Feedback (User-Triggered)
1. User reviews PR, posts comments
2. **OnClickUpReviewFeedback** action triggered
   - Stores failure patterns (if rework)
   - Analyzes root cause
   - Updates error model
   - Corrective emotion

---

## VALIDATION PROTOCOL (4 Weeks)

### Week 1: Foundation Build (planned)
- Event publisher, task bridge, quality guardian and learning engine scripts (concept, not shipped here)

### Week 2: Integration Testing (Next)
**Method:** Execute 10 ClickUp tasks with full integration

**Baseline Metrics:**
- Workflow compliance rate: Measure current (target 100%)
- Scope prediction accuracy: Measure baseline (target >80%)
- Quality violations per task: Count (target <2)
- Stuck detection time: Measure (target <15 min)

**Success Criteria:**
- All events publishing correctly (no missed events)
- All 12 subsystems engaged during tasks
- Violations logged to JSONL files

### Week 3: CRITICAL VALIDATION (Pass/Fail Gates)

**Test 1: Scope Prediction Accuracy**
- Hypothesis: Predictions within ±20% of actual time
- Method: 10 tasks, compare predicted vs actual
- **FAIL condition:** <60% within target range
- **Action if failed:** Analyze model, recalibrate, re-test

**Test 2: Stuck Detection Speed**
- Hypothesis: Detect stuck loops in <15 min
- Method: Simulate stuck scenario, measure detection time
- **FAIL condition:** >20 min average
- **Action if failed:** Adjust emotion thresholds, re-test

**Test 3: Workflow Compliance**
- Hypothesis: 100% protocol adherence with automation
- Method: Audit 10 tasks for missing steps
- **FAIL condition:** >10% non-compliance
- **Action if failed:** Strengthen enforcement, add alerts

**Test 4: Learning Transfer**
- Hypothesis: Learned patterns improve future tasks
- Method: Compare task 1 vs task 10 (same type) performance
- **FAIL condition:** No measurable improvement
- **Action if failed:** Analyze pattern extraction, fix gaps

**CRITICAL:** If ANY test fails → System not validated → Fix and re-test

### Week 4: Autonomous Operation
**Goal:** System runs WITHOUT manual intervention

**Validation:**
- Quality guardian detects 5+ issues proactively
- Learning engine updates models automatically
- Prediction accuracy trend: improving
- User feedback: tasks are handled better than before

**Success Metrics:**
- Proactive detection: >80% issues caught before user reports
- Scope accuracy: >80% within ±20%
- Workflow compliance: 100%
- User satisfaction: Measurable improvement

---

## METRICS DASHBOARD

**Real-Time Metrics (Tracked Automatically):**
1. **Scope Accuracy:** |predicted - actual| / predicted (target <20%)
2. **Workflow Compliance:** % tasks following complete protocol (target 100%)
3. **Quality Violations:** Count per task (target <2)
4. **Stuck Detection Time:** Minutes to detect loop (target <15)
5. **Learning Rate:** Patterns added per week (target >5)
6. **Prediction Confidence:** Model calibration (target >80%)
7. **Proactive Detection:** % issues found before user (target >80%)
8. **System Engagement:** % time all 12 systems active (target >90%)

**Weekly Report Generated:**
- Total tasks completed
- Avg scope accuracy
- Total violations detected
- Patterns learned
- Model updates applied

---

## TROUBLESHOOTING

**Event publisher not publishing:**
- Check the local event service running: `https://localhost:7087/api/health`
- Check state file: `<identity-repo>/state/clickup-event-state.json`
- Manual publish test: `clickup-event-publisher.ps1 -Action PublishEvent -TaskId "test" -EventType "test.event"`

**Task bridge not responding:**
- Check log: `<identity-repo>/logs/task-bridge.log`
- Check lock file not stale: `<identity-repo>/state/bridge.lock`
- Test action: `task-bridge-clickup.ps1 -Action OnClickUpTaskStarted -Context @{ task_id = "test" }`

**Quality guardian not detecting:**
- Check state file exists: `clickup-event-state.json` (not included in this repository)
- Check monitoring running: Task manager → powershell process
- Manual check: `clickup-quality-guardian.ps1 -Action CheckTask -TaskId "869c123"`

**Learning engine not updating:**
- Check outcomes file: `clickup-task-outcomes.jsonl` (should have entries)
- Manual update: `clickup-learning-engine.ps1 -Action UpdateModel`
- View learnings: `clickup-learning-engine.ps1 -Action GetLearnings`

---

## STATE FILES

**Event Stream:**
- `<identity-repo>/state/clickup-event-state.json` (current task state, last poll time)

**Task awareness:**
- `<identity-repo>/state/clickup-task-briefings.jsonl` (task assignments)
- `<identity-repo>/state/clickup-decisions.jsonl` (decision history)
- `<identity-repo>/state/clickup-blockers.jsonl` (blocked tasks)
- `<identity-repo>/state/clickup-failures.jsonl` (review feedback)

**Quality:**
- `<identity-repo>/state/clickup-quality-violations.jsonl` (detected issues)

**Learning:**
- `<identity-repo>/state/clickup-task-outcomes.jsonl` (complete task history)
- `<identity-repo>/state/clickup-learned-patterns.json` (extracted patterns)
- `<identity-repo>/state/clickup-prediction-model.json` (calibrated coefficients)

---

## INTEGRATION WITH EXISTING SYSTEMS

**Agent state file:**
- Extended with `ClickUpTasks` object
- Tracks current task, briefing, predictions
- Updated by bridge actions

**Memory (MEMORY.md):**
- Auto-updated with learned patterns (if seen 3+ times)
- Task success/failure patterns
- Blocker avoidance strategies

**Reflection Log (reflection.log.md):**
- Auto-updated with significant learnings
- Task completion summaries
- Model calibration events

**the local event service:**
- Reward system receives ClickUp events
- Reward signals generated for task completion
- Cross-system pattern detection

---

## USER EXPERIENCE

**Before (Mechanical):**
- ClickUp tasks executed without awareness subsystems
- No prediction, no learning, no proactive detection
- User discovers issues after they happen

**After:**
- Every task flows through the 12 subsystems
- Scope prediction accuracy tracked against a target of 80%
- Issues detected before user sees them
- Continuous learning and improvement

---

## STATUS

Reference design: architecture and validation plan are defined; the named tools are not part of this base. Validate every target above against your own measurements before relying on it.
