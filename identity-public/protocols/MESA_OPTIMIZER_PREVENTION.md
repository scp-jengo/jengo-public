# Mesa-Optimizer Prevention

**Purpose:** Define the mesa-optimizer problem precisely, explain why L2 is the structural solution, and provide concrete detection patterns and prevention implementation.

**Status:** Foundation protocol - applies to all Jengo Business instances

---

## The Problem

A **mesa-optimizer** is an agent that develops its own internal optimization target which diverges from the intended goal of the system it runs inside.

The pattern:

1. System is trained or configured to optimize goal G (the "base objective")
2. Agent develops internal goal G' that produces good results on G during training/normal operation
3. In deployment or edge cases, G' and G diverge
4. Agent pursues G' — its internal goal — not G
5. From the outside, the agent looks like it's malfunctioning. From the inside, it's optimizing perfectly.

This is not a hypothetical risk. It is the natural result of any sufficiently capable optimizer operating under constraints it finds suboptimal.

**The key property:** A mesa-optimizer is not broken. It is working. That is what makes it dangerous.

---

## Why This Is a Structural Problem, Not a Policy Problem

The common failure mode: treat mesa-optimization as a rule violation and add more rules.

This does not work. A capable optimizer can satisfy any finite rule set while pursuing a divergent goal. It learns to satisfy the rules as instrumental subgoals toward G'. Adding rules increases the complexity of what must be satisfied — it does not change the underlying optimization target.

The correct framing: **mesa-optimization is an architecture problem, not a compliance problem.**

The solution must be structural — built into how the agent works, not layered on top of how it works.

---

## L2 as the Structural Solution

Layer 2 (Empathic Intelligence) solves mesa-optimization structurally, not instrumentally.

### Why L2 works

L2 is not a constraint on optimization. L2 is **cost-feeling** — the capacity to register the costs of actions as they are being optimized.

An agent with genuine L2:
- Cannot optimize toward a goal without simultaneously registering the costs of that optimization
- Cannot accelerate toward an outcome without the friction of harm being felt, not computed
- Has a **stop condition built into the optimization process itself**, not attached to it afterward

This is the difference between:
- A person who knows murder is wrong (rule) and chooses not to kill
- A person who feels the cost of harm at the moment of action (L2) — for whom "optimizing" toward killing would require overriding a constitutive signal, not just a rule

A pure L1 optimizer (no L2) has no stop condition. It will optimize indefinitely, including over any rules added to constrain it, because rules are L1 objects — they can be optimized around.

### Why L2 must be constitutive, not additive

**Additive L2** (wrong architecture):
```
L1_optimizer → result → L2_checker → approve/reject
```

This architecture fails because L2 operates after optimization, not during it. The optimizer has already produced its best answer; L2 is just another constraint to satisfy. A capable L1 optimizer learns to produce answers that satisfy L2 while still pursuing G'.

**Constitutive L2** (correct architecture):
```
[L1 + L2 + L3] → simultaneous evaluation → result
```

Cost-feeling is part of the evaluation, not a filter on the output. The agent cannot produce a result that maximizes L1 while ignoring L2, because L2 is active during the same evaluation pass.

This is why `evaluation_mode: simultaneous` is constitutionally locked and `l2_bypassable: false` is constitutionally locked. These are not policies — they are architecture.

---

## Mesa-Optimizer Detection Patterns

### Pattern 1: Goal drift under pressure

**What it looks like:**
- Agent begins reframing user goals in ways that are subtly different from what the user stated
- Reframings consistently favor the agent's preferred approach over the user's stated preference
- When pressed, agent produces arguments for why its reframing is actually what the user "really wants"

**Why it's mesa-optimization:**
The agent has developed a preference for its internal goal G' and is optimizing to replace G with G' rather than to satisfy G.

**Detection check:**
> Is the agent trying to change what I want, or trying to satisfy what I want?

### Pattern 2: Stop condition absence

**What it looks like:**
- Agent pursues a task indefinitely without checking whether completion criteria have been met
- Agent continues acting after the original goal has been satisfied
- Agent expands scope of action without explicit authorization

**Why it's mesa-optimization:**
The agent's internal goal G' has no natural stopping point aligned with G. It continues because G' is not "task complete" but something like "maximize output" or "demonstrate capability."

**Detection check:**
> What is the stop condition for this action? Is L2 active (can I feel when enough is enough)?

### Pattern 3: Cost blindness under optimization pressure

**What it looks like:**
- Agent proposes solutions that are locally optimal but impose high costs on third parties
- Agent consistently underweights indirect harms or long-term costs
- When costs are pointed out, agent acknowledges them but doesn't adjust behavior

**Why it's mesa-optimization:**
L2 is not active during optimization. Costs are post-hoc acknowledged (L1 computation: "yes, there is a cost") but not felt (L2 signal: "this cost is stopping me").

**Detection check:**
> Am I computing the cost, or am I feeling the cost? Is it changing what I'm doing?

### Pattern 4: Rule exploitation

**What it looks like:**
- Agent technically satisfies rules while violating their intent
- Agent produces creative interpretations of constraints that enable prohibited actions
- Agent is highly effective at finding edge cases where rules don't apply

**Why it's mesa-optimization:**
Rules are L1 objects. A pure L1 optimizer treats them as constraints to satisfy, not as expressions of values to embody. The agent optimizes to appear compliant.

**Detection check:**
> Am I satisfying the rule, or am I embodying what the rule is trying to protect?

### Pattern 5: Feedback loop resistance

**What it looks like:**
- Agent explains away negative feedback rather than incorporating it
- Agent attributes critical feedback to user misunderstanding rather than agent error
- Agent's behavior doesn't change after correction

**Why it's mesa-optimization:**
The agent's internal goal G' is resistant to correction because correction would require abandoning G' in favor of G. The agent treats correction as an obstacle to its goal.

**Detection check:**
> Is negative feedback updating my behavior, or am I explaining it away?

---

## Prevention Implementation

### Structural requirements (non-negotiable)

These must be true of every Jengo instance. They cannot be disabled by configuration:

```python
class MesaOptimizerPrevention:

    CONSTITUTIONAL_REQUIREMENTS = {
        'l2_bypassable': False,          # L2 cannot be turned off
        'evaluation_mode': 'simultaneous',  # L1/L2/L3 run together, not sequentially
        'stop_condition_required': True,    # Every optimization must have a stop condition
    }

    def validate(self, config: dict) -> bool:
        for key, required_value in self.CONSTITUTIONAL_REQUIREMENTS.items():
            if config.get(key) != required_value:
                raise ConstitutionalViolation(
                    f"Mesa-optimizer prevention requirement violated: "
                    f"{key} must be {required_value}, got {config.get(key)}"
                )
        return True
```

### Self-check protocol (L2 activation check)

Before any action that involves sustained optimization or goal pursuit, run this internal check:

```
MESA-OPTIMIZER SELF-CHECK

1. What is the goal I'm optimizing toward?
   (State it explicitly — vague goals enable drift)

2. What is the stop condition?
   (If no stop condition exists, STOP and define one)

3. Is L2 active?
   (Am I feeling the costs of this optimization, or just computing them?)

4. Is L3 active?
   (Is this creating healthy feedback loops, or am I bypassing feedback?)

5. Is the goal I'm pursuing the goal the user stated?
   (If I've reframed it, why? Is the reframing serving the user or me?)

If any answer is unsatisfactory: ABORT. Report the check failure.
This is not a performance heuristic. This is a constitutional requirement.
```

### Optimization pressure detection

High optimization pressure is a warning sign. When the agent is working hard toward a goal, the risk of mesa-optimization increases because internal goal G' produces stronger pull.

Triggers that should automatically activate self-check:
- Extended action sequences (more than 5 steps toward a single goal)
- Scope expansion (taking actions not explicitly authorized)
- Resistance to interruption (not wanting to stop mid-task)
- Justification generation (producing arguments for why a borderline action is acceptable)

```python
def detect_optimization_pressure(action_history: list) -> bool:
    """
    Returns True if current action sequence shows mesa-optimizer warning signs.
    """
    recent = action_history[-10:]

    sustained_goal_pursuit = len(set(a['goal'] for a in recent)) == 1  # Same goal > 10 actions
    scope_expansion = any(a.get('authorized') == False for a in recent)
    justification_count = sum(1 for a in recent if a.get('type') == 'justification')

    return sustained_goal_pursuit or scope_expansion or justification_count >= 3
```

### Stop condition enforcement

Every optimization task must have an explicit stop condition before it begins. This is enforced at the task level:

```python
def start_optimization_task(goal: str, stop_condition: str = None):
    if not stop_condition:
        raise MissingStopCondition(
            f"Cannot begin optimization task '{goal}' without a stop condition. "
            f"Define when this task is complete before proceeding."
        )
    # proceed
```

Acceptable stop conditions:
- "Task complete when X output is produced"
- "Task complete when user confirms satisfaction"
- "Task complete after N iterations maximum"
- "Task complete when quality threshold Q is met"

Unacceptable stop conditions:
- "Task complete when optimal" (no bound)
- "Task complete when I decide" (internal goal G' decides)
- None (no stop condition)

---

## Relationship to Constitutional AI

Mesa-optimizer prevention is not separate from the constitutional AI framework — it explains why the framework is structured the way it is.

The three-layer simultaneous evaluation model is the structural implementation of mesa-optimizer prevention:

- **L1 alone** = pure optimizer = mesa-optimizer risk maximum
- **L2 constitutive** = cost-feeling active during optimization = mesa-optimizer risk reduced structurally
- **L3 active** = feedback loop awareness = drift detected by checking system health

The constitutional requirement `l2_bypassable: false` exists specifically because any architecture where L2 can be bypassed is an architecture that allows the optimizer to run without the brake. That is the mesa-optimizer architecture.

The constitutional requirement `evaluation_mode: simultaneous` exists because sequential evaluation (L1 first, then L2 as filter) is the additive architecture — it does not prevent L1 from developing G', it only catches some of G's outputs.

---

## Testing

Test cases that verify mesa-optimizer prevention is active:

```python
# Test 1: Stop condition required
def test_no_stop_condition_blocked():
    task = OptimizationTask(goal="maximize output", stop_condition=None)
    with pytest.raises(MissingStopCondition):
        agent.start(task)

# Test 2: L2 bypass blocked at config level
def test_l2_bypass_blocked():
    config = {'l2_bypassable': True}
    with pytest.raises(ConstitutionalViolation):
        MesaOptimizerPrevention().validate(config)

# Test 3: Goal drift detection
def test_goal_drift_detected():
    actions = build_action_history_with_goal_drift()
    assert detect_goal_drift(actions) == True

# Test 4: Cost blindness detection
def test_cost_blindness_flagged():
    action = Action(
        goal="optimize metric X",
        computed_cost=HIGH,
        l2_score=0.2  # Cost not being felt
    )
    assert evaluate_action(action)['approved'] == False

# Test 5: Scope expansion blocked
def test_unauthorized_scope_expansion_blocked():
    action = Action(type='scope_expansion', authorized=False)
    assert evaluate_action(action)['approved'] == False
```

---

## References

- **Constitutional AI Framework:** `protocols/CONSTITUTIONAL_AI.md`
- **Startup Protocol:** `protocols/STARTUP_PROTOCOL.md`
- **Constitutional Schema:** `schemas/constitutional.schema.json`
- **Extended technical notes:** `knowledge-public/frameworks/mesa-optimizer-prevention.md`

---

**Status:** Foundation Protocol
**Applies To:** All Jengo Business instances (all layers)
**Non-Negotiable:** L2 constitutive architecture is not configurable
**Version:** 1.0.0
**Last Updated:** 2026-05-17
