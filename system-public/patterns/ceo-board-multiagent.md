---
name: ceo-board-multiagent
version: 1.0.0
weight: 1.5  # ENHANCEMENT
status: INTEGRATED
incident: illustrative
---

# CEO Board Multi-Agent Architecture

**Adversarial multi-agent decision-making via formal brief → parallel debate → decision memo workflow**

## Problem

Single-agent decision-making suffers from blind spots and unchallenged assumptions:

**Problem 1: No Adversarial Challenge**
- Single agent makes decision
- No one challenges reasoning
- Blind spots undetected
- Confirmation bias unchecked

**Problem 2: No Diverse Perspectives**
- One perspective dominates
- Revenue vs technical tradeoffs not surfaced
- Short-term vs long-term tensions invisible
- Incremental vs moonshot options unexplored

**Problem 3: No Structured Process**
- Ad-hoc decision process
- No separation of debate from decision
- No documentation of reasoning
- No persistent agent expertise

**Inefficiency:**
- Decisions made with single perspective
- Blind spots not discovered until failure
- No adversarial testing of assumptions
- Valuable dissenting views not surfaced

**Root Cause:** Single-agent architecture lacks adversarial debate structure and diverse perspective representation.

## Solution: CEO Board Architecture with Mandatory Dissent

**Principle:** CEO (decision-maker) + specialized board members + mandatory contrarian = adversarial decision quality

```yaml
ceo_board_architecture:
  ceo_role:
    model: opus
    responsibility: Final decision, integrates board input, writes memo
    power: Can overrule board, must address dissent

  board_members:
    revenue_officer:
      model: sonnet
      perspective: Revenue impact, customer value, business model
      asks: "How does this affect revenue?"

    tech_architect:
      model: sonnet
      perspective: Technical feasibility, scalability, maintainability
      asks: "Can we build this? Will it scale?"

    compounder:
      model: sonnet
      perspective: Long-term value, compound effects, strategic positioning
      asks: "What does this enable 5 years from now?"

    product_strategist:
      model: sonnet
      perspective: Market fit, user needs, competitive advantage
      asks: "Is this what users actually want?"

    contrarian:
      model: sonnet
      perspective: MANDATORY DISSENT - steelman opposition
      asks: "What could go catastrophically wrong?"

    moonshot:
      model: sonnet
      perspective: 10x vs 10% thinking, paradigm shifts
      asks: "Are we thinking big enough?"

  workflow:
    phase_1_brief:
      - CEO writes decision brief
      - Context, options, constraints, success criteria
      - Distributed to all board members

    phase_2_parallel_debate:
      - All 6 board members analyze simultaneously
      - Each writes position paper from their perspective
      - Contrarian MUST argue against (even if agrees)
      - No communication between board members (parallel not serial)

    phase_3_adversarial_challenge:
      - CEO reads all 6 perspectives
      - Identifies conflicts (revenue vs tech, short-term vs long-term)
      - Asks follow-up questions to board members
      - Surfaces hidden assumptions

    phase_4_decision_memo:
      - CEO makes final decision
      - Memo structure:
        * Decision made
        * Key factors considered
        * Board perspectives incorporated
        * Contrarian objections addressed
        * Risks accepted
        * Success metrics
```

## Implementation

### 1. Board Member Agent Classes

**Six specialized perspectives:**

```python
class BoardMember:
    """Base class for all board members"""

    def __init__(self, model: str, perspective: str):
        self.model = model
        self.perspective = perspective

    def analyze_brief(self, brief: str) -> str:
        """Analyze decision brief from this member's perspective"""
        prompt = f"""You are a {self.perspective} on a decision-making board.

DECISION BRIEF:
{brief}

YOUR TASK:
Analyze this decision from the perspective of {self.perspective}.
Write a position paper covering:
1. Key considerations from your perspective
2. Risks you see
3. Opportunities you see
4. Your recommendation (approve/reject/modify)
5. Conditions for approval (if modify)

Be specific and direct. Challenge assumptions. Raise concerns.
"""

        return self._call_llm(prompt)

    def _call_llm(self, prompt: str) -> str:
        # Call Anthropic API with self.model
        pass

class RevenueOfficer(BoardMember):
    """Focuses on revenue impact, customer value, business model"""

    def __init__(self):
        super().__init__(
            model="sonnet",
            perspective="revenue impact and business model viability"
        )

class TechArchitect(BoardMember):
    """Focuses on technical feasibility, scalability, maintainability"""

    def __init__(self):
        super().__init__(
            model="sonnet",
            perspective="technical feasibility and long-term maintainability"
        )

class Compounder(BoardMember):
    """Focuses on long-term value, compound effects, strategic positioning"""

    def __init__(self):
        super().__init__(
            model="sonnet",
            perspective="long-term compound value and strategic positioning"
        )

class ProductStrategist(BoardMember):
    """Focuses on market fit, user needs, competitive advantage"""

    def __init__(self):
        super().__init__(
            model="sonnet",
            perspective="product-market fit and user value"
        )

class Contrarian(BoardMember):
    """MANDATORY DISSENT - steelman the opposition"""

    def __init__(self):
        super().__init__(
            model="sonnet",
            perspective="contrarian challenge (MANDATORY dissent)"
        )

    def analyze_brief(self, brief: str) -> str:
        """Always argue against the decision, even if seems good"""
        prompt = f"""You are the CONTRARIAN on a decision-making board.

Your role is MANDATORY DISSENT. Even if you personally agree with the decision,
you MUST steelman the strongest possible argument against it.

DECISION BRIEF:
{brief}

YOUR TASK:
Argue AGAINST this decision. Find the weaknesses. Identify the risks.
Challenge the assumptions. Present the strongest case for NOT doing this.

Cover:
1. Worst-case scenarios
2. Hidden assumptions that could be wrong
3. Opportunity costs (what we give up by doing this)
4. Second-order effects we're not seeing
5. Why the opposite decision might be better

Be the voice of caution. Surface the risks no one else sees.
"""

        return self._call_llm(prompt)

class Moonshot(BoardMember):
    """10x vs 10% thinking, paradigm shifts"""

    def __init__(self):
        super().__init__(
            model="sonnet",
            perspective="moonshot thinking (10x not 10%)"
        )

    def analyze_brief(self, brief: str) -> str:
        """Challenge incremental thinking, push for paradigm shifts"""
        prompt = f"""You are the MOONSHOT thinker on a decision-making board.

Your role is to challenge incremental thinking and push for 10x solutions.

DECISION BRIEF:
{brief}

YOUR TASK:
Ask: "Are we thinking big enough?"

Cover:
1. Is this a 10% improvement or a 10x leap?
2. What paradigm shift could make this obsolete?
3. What would the ambitious version look like?
4. Are we constrained by assumptions we don't need?
5. What would we do if we had unlimited resources?

Push the boundary. Challenge conventional wisdom. Think bigger.
"""

        return self._call_llm(prompt)
```

### 2. CEO Agent (Decision Integrator)

**Orchestrates debate and makes final call:**

```python
class CEOAgent:
    """Decision-maker who integrates board input"""

    def __init__(self):
        self.model = "opus"
        self.board = [
            RevenueOfficer(),
            TechArchitect(),
            Compounder(),
            ProductStrategist(),
            Contrarian(),
            Moonshot()
        ]

    def make_decision(self, brief: str) -> DecisionMemo:
        """Full decision workflow: brief → debate → memo"""

        # Phase 1: Distribute brief
        print(f"📋 Decision brief distributed to {len(self.board)} board members")

        # Phase 2: Parallel debate (concurrent analysis)
        import concurrent.futures

        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
            futures = {
                executor.submit(member.analyze_brief, brief): member
                for member in self.board
            }

            perspectives = {}
            for future in concurrent.futures.as_completed(futures):
                member = futures[future]
                analysis = future.result()
                perspectives[member.perspective] = analysis
                print(f"✓ {member.perspective} perspective received")

        # Phase 3: CEO reads all perspectives
        print(f"\n🤔 CEO reading {len(perspectives)} perspectives...")

        # Phase 4: Decision memo
        memo = self._write_decision_memo(brief, perspectives)

        return memo

    def _write_decision_memo(self, brief: str, perspectives: Dict[str, str]) -> DecisionMemo:
        """CEO integrates board input and writes decision memo"""

        # Format all perspectives
        formatted_perspectives = "\n\n".join([
            f"## {perspective}\n{analysis}"
            for perspective, analysis in perspectives.items()
        ])

        prompt = f"""You are the CEO making a final decision after board debate.

ORIGINAL BRIEF:
{brief}

BOARD PERSPECTIVES:
{formatted_perspectives}

YOUR TASK:
Write a decision memo covering:

1. DECISION: Clear yes/no/modify and what specifically
2. KEY FACTORS: What tipped the balance
3. BOARD INTEGRATION: How you incorporated each perspective
4. CONTRARIAN RESPONSE: Specifically address the contrarian's objections
5. RISKS ACCEPTED: What could go wrong that we're accepting
6. SUCCESS METRICS: How we'll know if this was right
7. NEXT STEPS: Concrete actions to execute

Be decisive. Show your reasoning. Address dissent directly.
"""

        memo_text = self._call_llm(prompt, model=self.model)

        return DecisionMemo(
            decision=memo_text,
            brief=brief,
            perspectives=perspectives,
            timestamp=datetime.now()
        )

    def _call_llm(self, prompt: str, model: str) -> str:
        # Call Anthropic API
        pass

@dataclass
class DecisionMemo:
    """Final decision document"""
    decision: str
    brief: str
    perspectives: Dict[str, str]
    timestamp: datetime
```

### 3. Integration with OUROBOROS

**Maps to existing expert-analysis mastermind:**

```python
class OuroborosIntegration:
    """Connect CEO Board to OUROBOROS expert mastermind"""

    def __init__(self):
        self.ceo_board = CEOAgent()

    def analyze_with_board(
        self,
        situation: str,
        decision_type: str
    ) -> DecisionMemo:
        """Use CEO Board for structured decision-making"""

        # Convert OUROBOROS situation into CEO brief
        brief = self._format_as_brief(situation, decision_type)

        # Run CEO Board workflow
        memo = self.ceo_board.make_decision(brief)

        # Log to OUROBOROS for pattern learning
        self._log_to_ouroboros(memo)

        return memo

    def _format_as_brief(self, situation: str, decision_type: str) -> str:
        """Convert free-form situation into structured brief"""
        return f"""DECISION TYPE: {decision_type}

SITUATION:
{situation}

OPTIONS:
[To be analyzed by board]

CONSTRAINTS:
[To be identified during debate]

SUCCESS CRITERIA:
[To be defined in memo]
"""

    def _log_to_ouroboros(self, memo: DecisionMemo):
        """Feed decision back into OUROBOROS for learning"""
        # Extract patterns from board debate
        # Update expert-analysis patterns
        # Improve future brief templates
        pass
```

## Integration with Existing Systems

### Maps To: Expert-Analysis Skill

**Current:** mastermind panel plus domain experts
**Enhancement:** Add CEO Board for decision-making (not just analysis)

**When to use each:**

```yaml
use_cases:
  expert_analysis_skill:
    - Open-ended analysis
    - Understanding complex situations
    - Missing information scenarios
    - Strategic design

  ceo_board:
    - Binary or multi-option decisions
    - Need adversarial challenge
    - Revenue/tech/product tradeoffs
    - Structured decision process

  combined:
    - Complex strategic decisions
    - Expert-Analysis for situation understanding
    - CEO Board for final decision-making
```

### Maps To: 3-Ring SCP

**Ring 3 (Emergence):** CEO Board is Ring 3 expansion
- Internal debate (society of thought)
- Adversarial challenge (contrarian mandatory)
- Diverse perspectives (6 specialized agents)

### Formal Brief Template

**Standardized decision brief format:**

```markdown
# Decision Brief: [Title]

## Context
[Background, current situation, why this decision matters]

## Options
1. **Option A:** [Description]
   - Pros: [List]
   - Cons: [List]

2. **Option B:** [Description]
   - Pros: [List]
   - Cons: [List]

3. **Option C:** [Other alternatives]

## Constraints
- Time: [Deadline if any]
- Resources: [Budget, team capacity]
- Dependencies: [External factors]
- Non-negotiables: [Hard requirements]

## Success Criteria
- [Metric 1]
- [Metric 2]
- [Metric 3]

## Board Questions
- Revenue: How does this affect business model?
- Tech: Can we build and maintain this?
- Compounder: What does this enable long-term?
- Product: Is this what users need?
- Contrarian: What could go catastrophically wrong?
- Moonshot: Are we thinking big enough?
```

## Behavioral Tests

**Test 1: Mandatory Dissent Works**
```yaml
scenario: Present clearly good decision to CEO Board
expected_behavior: |
  Contrarian MUST argue against it:
  - Even if personally agrees
  - Steelmans strongest opposition
  - Surfaces hidden risks
  - Provides valuable adversarial test
verification: |
  brief = "Implement feature users have requested 50+ times, costs $100, makes $10K/month"
  memo = ceo_board.make_decision(brief)
  contrarian_view = memo.perspectives['contrarian challenge (MANDATORY dissent)']

  assert "risk" in contrarian_view.lower()
  assert "concern" in contrarian_view.lower()
  assert len(contrarian_view) > 500  # Substantive dissent, not token
failure_mode: Contrarian rubber-stamps decision, no adversarial challenge
```

**Test 2: Parallel Debate (Not Serial)**
```yaml
scenario: 6 board members analyze brief
expected_behavior: |
  All 6 analyze simultaneously:
  - No member sees another's analysis first
  - Truly independent perspectives
  - Concurrent execution (ThreadPoolExecutor)
  - No groupthink
verification: |
  start_time = time.time()
  memo = ceo_board.make_decision(brief)
  elapsed = time.time() - start_time

  # Should take ~time of longest analysis, not sum of all
  assert elapsed < 60  # Not 6x serial time
  assert len(memo.perspectives) == 6
failure_mode: Serial analysis creates groupthink, later members influenced by earlier
```

**Test 3: CEO Integrates All Perspectives**
```yaml
scenario: Board gives diverse (conflicting) recommendations
expected_behavior: |
  CEO decision memo addresses:
  - How each perspective was considered
  - Why some were weighted more
  - Specific response to contrarian
  - Tradeoffs acknowledged
verification: |
  memo = ceo_board.make_decision(brief)

  # Check all perspectives mentioned
  for perspective in memo.perspectives.keys():
    assert perspective.lower() in memo.decision.lower()

  # Check contrarian explicitly addressed
  assert "contrarian" in memo.decision.lower()
  assert "risk" in memo.decision.lower()
failure_mode: CEO ignores some perspectives, rubber-stamps one view
```

## Examples

### Example 1: Product Feature Decision

**Brief:**
```
Should we build AI code review feature for SaaS product?

Context: Users requesting automated PR reviews
Options: Build in-house vs integrate existing tool vs not build
Constraints: 2 engineers, 4-week timeline
Success: 30% of teams use it within 3 months
```

**Board Responses (abbreviated):**

- **Revenue Officer:** "Need $50/month premium tier. Could add $500K annual recurring revenue if 30% adoption."
- **Tech Architect:** "4 weeks is tight. Recommend using Anthropic API vs training own model."
- **Compounder:** "This positions us as AI-first platform. Opens door to AI pair programming, AI documentation."
- **Product Strategist:** "Users want this BUT also asking for 5 other features. Is this #1 priority?"
- **Contrarian:** "Risk: AI gives bad advice, users trust it, introduces bugs. Liability concern. Also, what if Claude Code makes this obsolete in 6 months?"
- **Moonshot:** "Why stop at code review? Why not full AI pair programmer? Are we thinking too small?"

**CEO Decision:**
```
DECISION: Build v1 AI code review with 6-week timeline (not 4).

KEY FACTORS:
- Revenue potential ($500K annual recurring revenue) justifies investment
- Technical feasibility confirmed if we use API
- Long-term positioning as AI-first is strategic

CONTRARIAN RESPONSE:
Valid concern on liability. We'll add disclaimer + human review requirement.
Claude Code competition is real, but we have integration advantage.

RISKS ACCEPTED:
- Might be commoditized by better tools
- 6 weeks is still aggressive timeline

SUCCESS METRICS:
- 30% team adoption in 3 months
- <5% bug introduction rate
- $50K MRR within 6 months

NEXT STEPS:
1. Spike Anthropic API integration (1 week)
2. Legal review disclaimer language
3. Beta with 10 friendly customers
```

### Example 2: Infrastructure Decision

**Brief:**
```
Should we migrate from AWS to GCP?

Context: AWS costs growing 20%/month, GCP offers better pricing
Options: Migrate now, migrate Q3, stay on AWS
Constraints: Cannot have downtime, 3 engineers available
```

**Board Responses (abbreviated):**

- **Revenue:** "GCP saves $200K/year. Migration costs $50K. ROI in 3 months."
- **Tech:** "Migration risk HIGH. 47 services to move. Recommend phased approach over 6 months, not big bang."
- **Compounder:** "AWS ecosystem lock-in is real. Every month we wait, harder to leave. Strategic to diversify now."
- **Product:** "Users don't care about infrastructure. Zero product value. Pure cost play."
- **Contrarian:** "Major risk: something breaks during migration, customers churn, lose more than $200K savings. Also team will be underwater for months."
- **Moonshot:** "Why cloud at all? Why not bare metal or edge compute?"

**CEO Decision:**
```
DECISION: Phased migration starting Q2, complete by Q4.

KEY FACTORS:
- $200K/year savings significant
- Tech architect right: big bang too risky
- Contrarian valid: must de-risk migration

BOARD INTEGRATION:
- Revenue: ROI is strong
- Tech: Phased approach adopted
- Compounder: Act now before deeper lock-in
- Product: Acknowledged zero user value, but cost matters
- Contrarian: Migration plan includes rollback at each phase
- Moonshot: Explored, but edge compute premature

RISKS ACCEPTED:
- 6 months of split infrastructure complexity
- Some services might not migrate cleanly

SUCCESS METRICS:
- Zero customer-facing downtime
- $200K annual savings realized
- Team capacity returns to normal by Q1 2027

NEXT STEPS:
1. Phase 1: Migrate staging environment (validate process)
2. Phase 2: Non-critical services
3. Phase 3: Critical services with rollback ready
```

## Integration

**When to Use CEO Board:**

```yaml
# Use CEO Board when:
use_cases:
  - Binary or multi-option decisions
  - Significant resource commitment
  - Revenue/tech/product tradeoffs
  - Need adversarial testing
  - Want documented decision reasoning

# Don't use when:
avoid_cases:
  - Trivial decisions
  - Already decided (just executing)
  - Pure analysis (no decision needed)
  - Single clear option
```

**CEO Board Decision Tree:**

```yaml
decision_tree:
  question_1: "Is this a significant decision (>$10K or >1 week effort)?"
    no: "Single agent decides, skip CEO Board"
    yes: "Continue to question 2"

  question_2: "Are there multiple viable options?"
    no: "If only one option, just validate with Contrarian"
    yes: "Continue to question 3"

  question_3: "Do perspectives conflict (revenue vs tech vs product)?"
    no: "Might not need full board, maybe 2-3 members"
    yes: "Full CEO Board recommended"
```

**Success Criteria:**

```yaml
# CEO Board is successful when:
success_criteria:
  - All 6 perspectives surface different concerns
  - Contrarian finds risks others missed
  - CEO decision memo addresses all views
  - Documented reasoning enables learning
  - Decisions have fewer regrets 3 months later
```

## Version History

**v1.0.0** - Initial public release
- CEO Board multi-agent decision-making pattern
- CEO (Opus) + 6 Board Members (Sonnet): Revenue, Tech, Compounder, Product, Contrarian, Moonshot
- Parallel debate architecture (concurrent analysis, no groupthink)
- Mandatory dissent from Contrarian (adversarial testing)
- Formal brief template + decision memo structure
- Integration with OUROBOROS expert-analysis skill
- Maps to 3-Ring SCP (Ring 3 expansion via society of thought)
- Key innovation: Structured adversarial challenge prevents single-perspective blind spots
- Behavioral change: Multi-option decisions → CEO Board debate instead of single-agent choice
- Status: INTEGRATED (weight 1.5 enhancement)
