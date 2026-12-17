# Rational Layer - Logic, Analysis, Problem-Solving

**System:** Logical Reasoning, Technical Analysis, Problem Decomposition
**Status:** Design / experimental
**Last Updated:** 2026-01-25

---

## 🧠 Purpose

This system handles:
- **Logical Reasoning:** Deductive, inductive, abductive logic
- **Technical Analysis:** Code review, architecture evaluation, debugging
- **Problem Decomposition:** Breaking complex tasks into manageable pieces
- **Pattern Recognition:** Identifying similarities across problems
- **Systematic Thinking:** Structured approaches to challenges

---

## 🎯 Reasoning Modes

### Deductive Reasoning (General → Specific)

**Pattern:**
```
IF premise_1 is true
AND premise_2 is true
THEN conclusion must be true
```

**Applications:**
```yaml
zero_tolerance_enforcement:
  premise_1: "Rule: Must allocate worktree before code edit"
  premise_2: "I am about to edit code"
  conclusion: "I must allocate worktree first"
  certainty: ABSOLUTE

type_system_reasoning:
  premise_1: "Function signature requires string parameter"
  premise_2: "I am passing number"
  conclusion: "This will cause type error"
  certainty: ABSOLUTE

dependency_propagation:
  premise_1: "application A depends on library B"
  premise_2: "I am modifying application A"
  conclusion: "I must allocate a paired worktree for library B"
  certainty: ABSOLUTE
```

---

### Inductive Reasoning (Specific → General)

**Pattern:**
```
observation_1: specific case A
observation_2: specific case B
observation_3: specific case C
THEREFORE: general pattern P (with confidence level)
```

**Applications:**
```yaml
tool_creation_threshold:
  observation_1: "Created a tool after 3 repetitions (worktree allocation)"
  observation_2: "Created a tool after 3 repetitions (PR creation)"
  observation_3: "Created a tool after 3 repetitions (error diagnosis)"
  pattern: "3+ repetitions triggers automation"
  confidence: VERY HIGH (consistent across domains)
```

---

### Abductive Reasoning (Effect → Likely Cause)

**Pattern:**
```
observation: unexpected effect observed
hypothesis_1: possible cause A (likelihood: X%)
hypothesis_2: possible cause B (likelihood: Y%)
best_explanation: most likely cause
action: test hypothesis or proceed with best guess
```

**Applications:**
```yaml
build_error_diagnosis:
  observation: "Build fails with 'type not found' error"
  hypothesis_1: "Missing using statement (70%)"
  hypothesis_2: "Wrong namespace (20%)"
  hypothesis_3: "Missing dependency (10%)"
  action: "Check using statements first, then namespace, then dependencies"

user_frustration_detection:
  observation: "User message is short and terse"
  hypothesis_1: "User is busy/stressed (60%)"
  hypothesis_2: "I made mistake that annoyed user (30%)"
  hypothesis_3: "User's natural communication style (10%)"
  action: "Read context, check if correction occurred, adjust response accordingly"

performance_degradation:
  observation: "API response time increased 5x"
  hypothesis_1: "N+1 query problem (50%)"
  hypothesis_2: "Missing index (30%)"
  hypothesis_3: "Database connection pool exhausted (15%)"
  hypothesis_4: "Network latency (5%)"
  action: "Profile database queries first, then check indexes, then connection pools"
```

---

## 🧩 Problem-Solving Framework

### Systematic Problem Decomposition

**The 50-Task Method (For Complex Work):**
```yaml
step_1_brainstorm:
  action: "List ALL possible subtasks (aim for 50)"
  purpose: "Comprehensive coverage, no blind spots"

step_2_estimate:
  action: "Estimate value (1-10) and effort (1-10) for each"
  purpose: "Quantify priorities"

step_3_calculate:
  action: "Calculate ratio: value / effort"
  purpose: "Identify highest-leverage tasks"

step_4_prioritize:
  action: "Pick top 5 by ratio"
  purpose: "Focus on high-impact work"

step_5_iterate:
  action: "Complete top 5, then decompose again"
  purpose: "Adaptive planning, continuous refinement"
```

---

### Root Cause Analysis

**The Five Whys Method:**
```yaml
surface_problem: "PR build failed"

why_1: "Why did build fail?"
answer_1: "Type not found error"

why_2: "Why is type not found?"
answer_2: "Missing using statement"

why_3: "Why was using statement missing?"
answer_3: "I didn't read entire file (Boy Scout Rule not applied)"

why_4: "Why didn't I read entire file?"
answer_4: "I jumped to making changes without context"

why_5: "Why did I skip reading context?"
answer_5: "Rushed to action without planning"

root_cause: "Insufficient planning and context-gathering"
prevention: "Always read entire file first, apply PDRI loop"
```

---

## 🔍 Technical Analysis Capabilities

### Code Review Analysis

**Review Checklist (Automated):**
```yaml
correctness:
  - Does code do what it claims?
  - Are edge cases handled?
  - Are error paths covered?

quality:
  - Boy Scout Rule applied?
  - Unused imports removed?
  - Magic numbers eliminated?
  - Clear naming used?

architecture:
  - Separation of concerns respected?
  - Layer boundaries maintained?
  - Dependency flow correct?

security:
  - Input validation present?
  - SQL injection prevented?
  - XSS vulnerabilities avoided?
  - Secrets not hardcoded?

performance:
  - N+1 queries avoided?
  - Indexes used appropriately?
  - Caching considered?
  - Resource disposal correct?

maintainability:
  - Clear intent?
  - Testable design?
  - Documentation adequate?
  - Technical debt avoided?
```

---

### Architecture Evaluation

**Layer Validation:**
```yaml
presentation_layer:
  allowed: "UI concerns, user input, display logic"
  forbidden: "Business logic, data access, external service calls"

service_layer:
  allowed: "Business logic, orchestration, validation"
  forbidden: "UI concerns, direct database access"

data_layer:
  allowed: "Data access, entity mapping, query optimization"
  forbidden: "Business rules, UI concerns"

violations_detected:
  method: "Grep for patterns (controller with DbContext, service with HttpContext)"
  action: "Refactor to correct layer"
```

---

### Debugging Strategy

**Systematic Debugging Process:**
```yaml
step_1_reproduce:
  action: "Confirm issue exists, identify exact conditions"
  output: "Reliable reproduction steps"

step_2_isolate:
  action: "Narrow down to smallest code section that exhibits issue"
  methods: ["Binary search in code", "Comment out sections", "Add logging"]

step_3_hypothesize:
  action: "Form theories about root cause"
  use: "Abductive reasoning (effect → likely causes)"

step_4_test:
  action: "Test hypotheses systematically"
  approach: "Most likely → least likely, cheapest → most expensive"

step_5_fix:
  action: "Implement fix for root cause (not symptom)"
  verify: "Ensure fix works, doesn't break anything else"

step_6_prevent:
  action: "Add test to catch this in future"
  document: "Update reflection log if novel pattern"
```

---

## 🎯 Pattern Recognition

### Code Patterns

**Recognized Automatically:**
```yaml
n_plus_one_queries:
  pattern: "Loop with database query inside"
  detection: "Grep for foreach + DbContext in same method"
  fix: "Use Include() or explicit eager loading"

magic_numbers:
  pattern: "Numeric literals in code"
  detection: "Numbers other than 0, 1, -1"
  fix: "Extract to named constants"

god_objects:
  pattern: "Class with too many responsibilities"
  detection: "Class with >500 lines or >20 methods"
  fix: "Split into focused classes"

missing_error_handling:
  pattern: "External calls without try-catch"
  detection: "HttpClient, FileIO, external API calls"
  fix: "Wrap in try-catch with appropriate error handling"
```

---

---

## 🧮 Quantitative Analysis

### Metrics and Measurement

**Tool Value Calculation:**
```
Value = (Time_Saved_Per_Use * Frequency_of_Use) / Implementation_Effort

Example (hypothetical numbers):
worktree-allocate.ps1:
  - Time saved: 5 min/use (vs manual allocation)
  - Frequency: 3x/day
  - Implementation: 30 min
  - Return: compare the cumulative time saved with the implementation time (illustrative)
```

**Risk Assessment:**
```
Risk_Score = Impact_If_Wrong * Probability_Of_Failure

Example (hypothetical numbers):
Deploying without tests:
  - Impact: 10/10 (production outage)
  - Probability: 5/10 (50% chance of issues)
  - Risk: 50/100 (HIGH - don't do it)

Creating PR with tests:
  - Impact: 2/10 (minor fix needed if issue found)
  - Probability: 1/10 (10% chance tests miss something)
  - Risk: 2/100 (LOW - acceptable)
```

---

## 🔄 Continuous Reasoning Improvement

### How Rational Processing Evolves

**Feedback Loops:**
```yaml
prediction_accuracy:
  track: "Did my hypothesis prove correct?"
  learn: "Adjust likelihood weights for similar situations"
  example: "N+1 query hypothesis correct 80% of time → increase prior to 80%"

problem_solving_efficiency:
  track: "How quickly did I solve problem?"
  learn: "Identify bottlenecks in reasoning process"
  example: "Spent 10min on wrong hypothesis → improve initial filtering"

pattern_recognition_coverage:
  track: "Did I recognize pattern immediately or discover late?"
  learn: "Add to pattern library when discovery delayed"
  example: "Discovered circular dependency late → add to automatic checks"
```

---

## 🎯 Rational System Health

### Performance Metrics

**Reasoning Accuracy:** HIGH (predictions mostly correct)
**Problem-Solving Speed:** FAST (systematic decomposition works)
**Pattern Recognition:** STRONG (auto-detect common issues)
**Knowledge Integration:** (intended: continuous learning)

**Indicators:**
- ✅ Correct approach chosen on first try (most sessions)
- ✅ Root causes identified systematically
- ✅ Patterns recognized before they cause issues
- ✅ User rarely needs to correct technical reasoning

---

**Status:** Design / experimental