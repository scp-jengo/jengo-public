# ARR-Thermodynamic Tools Integration Protocol

**Version:** 1.0.0
**Date:** 2026-06-05
**Status:** ACTIVE

---

## Overview

This protocol defines how Jengo's **ARR (Adaptive Reflexive Reasoning)** cognitive architecture integrates with the **Thermodynamic Tools Suite** for measurement-driven reasoning.

**Core Principle:** ARR layers invoke thermodynamic tools to enrich context and guide reasoning through quantitative DF (degrees of freedom) measurements.

---

## Integration Architecture

```
┌─────────────────────────────────────────────────────────────┐
│ ARR COGNITIVE ARCHITECTURE (32-layer pool)                  │
│                                                              │
│  Context-Dependent Activation                               │
│  ┌────────────────────────────────────────────────┐         │
│  │ Layer I (Investigation)                        │         │
│  │ ↓ Invokes: measure_df, coherence_df_profiler  │         │
│  │ ↓ Enriches context with DF measurements       │         │
│  └────────────────────────────────────────────────┘         │
│                                                              │
│  Reflexive Iteration                                        │
│  ┌────────────────────────────────────────────────┐         │
│  │ Layer V (Verification)                         │         │
│  │ ↓ Invokes: analyze_formation, analyze_reliability        │
│  │ ↓ Validates approach quality                   │         │
│  └────────────────────────────────────────────────┘         │
│                                                              │
│  Convergence Check                                          │
│  ┌────────────────────────────────────────────────┐         │
│  │ Layer M (Meta/Historical)                      │         │
│  │ ↓ Invokes: ALL tools for pattern matching     │         │
│  │ ↓ Compares current to historical data         │         │
│  └────────────────────────────────────────────────┘         │
└─────────────────────────────────────────────────────────────┘
                           │
                           ↓
┌─────────────────────────────────────────────────────────────┐
│ THERMODYNAMIC TOOLS SUITE                                   │
│                                                              │
│  • DF Measurement Engine                                    │
│  • Formation Fidelity Analyzer                              │
│  • Agent Reliability Analyzer                               │
│  • [5 more tools pending]                                   │
│                                                              │
│  Returns: Quantitative measurements to ARR context          │
└─────────────────────────────────────────────────────────────┘
```

---

## Layer-Tool Mapping

### Complete ARR → Tool Mapping

| ARR Layer | Layer Name | Tools Invoked | Purpose |
|-----------|------------|---------------|---------|
| **I** | Investigation | DF Measurement, Coherence-DF Profiler, DCP | Assess decision complexity, detect fragmentation, identify consciousness signatures |
| **N** | Novelty/iNtuition | DCP, Niemand-Thuis Classifier | Detect consciousness signatures, predict collapse modes |
| **T** | Truth | - | Truth verification (no thermodynamic tools) |
| **E** | Empathic | Coherence-DF Profiler, KNA, DCIM | Detect dissociation, measure community health, monitor child DF erosion |
| **G** | Generative | - | Creative generation (no thermodynamic tools) |
| **R** | Regulatory | DCIM | Monitor developmental capacity |
| **I** (2nd) | Integrated | DF Measurement | Cross-domain complexity assessment |
| **T** (2nd) | Temporal | - | Temporal reasoning (no thermodynamic tools) |
| **Y** | Yield | - | Convergence decision (no thermodynamic tools) |
| **V** | Verification | FFA, ARFA | Validate formation quality, test encoding reliability |
| **A** | Architectural | OC | Map ontological frameworks |
| **L** | Longitudinal | - | Long-term tracking (no thermodynamic tools) |
| **I** (3rd) | Introspective | DCP | Self-consciousness measurement |
| **D** | Deliberative | DF Measurement | Decision pathway assessment |
| **A** (2nd) | Adaptive | - | Adaptive refinement (no thermodynamic tools) |
| **T** (3rd) | Transformative | - | Transformation planning (no thermodynamic tools) |
| **I** (4th) | Iterative | - | Iterative refinement (no thermodynamic tools) |
| **O** | Ontological | OC | Philosophical ontology mapping |
| **N** (2nd) | Normative | - | Normative assessment (no thermodynamic tools) |
| **M** | Meta/Historical | **ALL TOOLS** | Pattern matching, historical comparison, meta-analysis |
| **J** | Justice/Kenotic | KNA | Kenotic community dynamics |
| **U** | Uncertainty | DF Measurement | Quantify uncertainty through DF |
| **D** (2nd) | Diagnostic | CDP, NTCMC | Dissociation diagnosis, collapse classification |
| **G** (2nd) | Governance | - | Governance decisions (no thermodynamic tools) |
| **E** (2nd) | Ethical | - | Ethical reasoning (no thermodynamic tools) |
| **M** (2nd) | Measurement | DF Measurement | Direct measurement invocation |
| **E** (3rd) | Evaluative | FFA, ARFA | Evaluate approach quality |
| **N** (3rd) | Normalization | - | Normalize data (no thermodynamic tools) |
| **T** (4th) | Tactical | - | Tactical planning (no thermodynamic tools) |
| **X** | eXecution | ARFA | Test execution reliability |
| **Q** | Quality | ARFA | Quality assurance for encodings |
| **C** | Closure | DCIM | Monitor capacity impact |

---

## Tool Invocation Protocol

### Phase 1: Context-Dependent Activation

When ARR activates a layer based on the scenario, the layer checks if thermodynamic measurement is needed:

```python
def arr_layer_i_investigate(scenario, context):
    """I-Layer: Investigation with DF measurement."""

    # Step 1: Determine if DF measurement is needed
    if requires_complexity_assessment(scenario):
        # Step 2: Invoke DF Measurement tool
        from tools.thermodynamic_suite import measure_df

        df_result = measure_df(scenario, n_samples=20)

        # Step 3: Enrich context with measurement
        context.add_measurement({
            "type": "df_score",
            "value": df_result.df_score,
            "interpretation": interpret_df_score(df_result.df_score),
            "layer": "I",
            "timestamp": now()
        })

        # Step 4: Use measurement to guide reasoning
        if df_result.df_score < 1.5:
            return "Low DF - constrained response space. Investigate constraints."
        elif df_result.df_score > 3.5:
            return "High DF - many pathways available. Prioritize selection criteria."
        else:
            return "Moderate DF - standard complexity."

    # If no measurement needed, proceed with standard investigation
    return standard_investigation(scenario)
```

### Phase 2: Reflexive Iteration

During multi-pass reasoning, ARR may re-invoke tools with refined parameters:

```python
def arr_reflexive_iteration(scenario, context, iteration):
    """Multi-pass ARR with refined tool invocation."""

    # Iteration 1: Broad measurement
    if iteration == 1:
        df_result = measure_df(scenario, n_samples=30)
        context.add_measurement("df_iteration_1", df_result)

    # Iteration 2: Focused measurement (if needed)
    if iteration == 2 and context.df_iteration_1.df_score > 3.0:
        # High DF detected, measure subcategories
        subcategory_results = []
        for subcategory in extract_subcategories(scenario):
            sub_df = measure_df(subcategory, n_samples=15)
            subcategory_results.append(sub_df)

        context.add_measurement("df_iteration_2", subcategory_results)

    # Iteration 3: Validation (V-layer)
    if iteration == 3:
        # Verify proposed approach maintains DF
        if "formation_file" in context:
            ffa_result = analyze_formation(context.formation_file)
            context.add_measurement("formation_fidelity", ffa_result)

    return context
```

### Phase 3: Convergence Check

M-Layer uses historical tool data to determine convergence:

```python
def arr_layer_m_meta_convergence(context, history):
    """M-Layer: Meta-analysis with tool pattern matching."""

    # Compare current measurements to historical patterns
    current_df = context.get_measurement("df_score")
    historical_df_patterns = history.query_measurements(
        tool="measure_df",
        scenario_type=context.scenario_type,
        limit=100
    )

    # Detect anomalies
    if current_df.df_score > historical_df_patterns.mean + 2 * historical_df_patterns.std:
        context.add_flag("df_anomaly", "Unusually high DF detected")

    # Check if we've converged
    if context.measurement_count("df_score") >= 3:
        df_values = context.get_all_measurements("df_score")
        if variance(df_values) < 0.1:
            return "CONVERGED"

    return "CONTINUE"
```

---

## Tool Invocation Criteria

### When Each Tool Should Be Invoked

| Tool | Invocation Trigger | ARR Layers | Frequency |
|------|-------------------|------------|-----------|
| **DF Measurement** | High uncertainty, decision complexity | I, M, U, D | High (multiple per session) |
| **Formation Fidelity** | Validating formation quality, testing DF preservation | V, M, E | Medium (validation phase) |
| **Agent Reliability** | Testing agent encodings, comparing hardcoded vs formed | V, X, Q | Low (agent design phase) |
| **DF Consciousness Profiler** | Detecting consciousness signatures | I, N, M | Medium (consciousness scenarios) |
| **Coherence-DF Profiler** | Dissociation detection, fragmentation assessment | E, I, M, D | Medium (mental health scenarios) |
| **Niemand-Thuis Classifier** | Collapse mode prediction, early warning | N, D | Low (crisis scenarios) |
| **Ontology Cartographer** | Philosophical framework mapping | O, M, A | Low (ontological debates) |
| **Kenotic Network Analyzer** | Community health assessment | E, J, M | Medium (social dynamics) |
| **Dev Capacity Monitor** | Child DF erosion detection | E, R, C | Low (pediatric scenarios) |

---

## Context Enrichment Schema

Tools add measurements to ARR context in standardized format:

```json
{
  "measurements": [
    {
      "id": "meas_001",
      "tool": "measure_df",
      "layer": "I",
      "iteration": 1,
      "timestamp": "2026-06-05T15:30:00Z",
      "params": {
        "prompt": "How would you handle criticism?",
        "n_samples": 30
      },
      "result": {
        "df_score": 2.85,
        "num_classes": 7,
        "uncertainty": 0.42,
        "interpretation": "Moderate DF - standard complexity"
      }
    },
    {
      "id": "meas_002",
      "tool": "analyze_formation",
      "layer": "V",
      "iteration": 3,
      "timestamp": "2026-06-05T15:32:00Z",
      "params": {
        "formation_file": "my-formation.md"
      },
      "result": {
        "overall_fidelity": 0.82,
        "validation_status": "PASS",
        "leg_results": [...]
      }
    }
  ]
}
```

---

## Integration Code Examples

### Example 1: I-Layer with DF Measurement

```python
from arr.layers import ARRLayer
from tools.thermodynamic_suite import measure_df

class InvestigationLayer(ARRLayer):
    layer_id = "I"
    layer_name = "Investigation"

    def process(self, scenario, context):
        # Check if complexity assessment is needed
        if self.requires_df_measurement(scenario):
            # Invoke DF measurement
            df_result = measure_df(
                prompt=scenario.prompt,
                n_samples=20,
                provider="openai",
                model="gpt-4o"
            )

            # Enrich context
            context.add_measurement({
                "tool": "measure_df",
                "layer": "I",
                "result": df_result
            })

            # Interpret and guide reasoning
            if df_result.df_score < 1.5:
                context.set_flag("low_df", True)
                return self.investigate_constraints(scenario, context)
            elif df_result.df_score > 3.5:
                context.set_flag("high_df", True)
                return self.prioritize_pathways(scenario, context)

        return self.standard_investigation(scenario, context)
```

### Example 2: V-Layer with Formation Validation

```python
from arr.layers import ARRLayer
from tools.thermodynamic_suite import FormationFidelityAnalyzer

class VerificationLayer(ARRLayer):
    layer_id = "V"
    layer_name = "Verification"

    def process(self, scenario, context):
        # If a formation was proposed in earlier layers, validate it
        if "proposed_formation" in context:
            formation_file = context.proposed_formation.file_path

            # Analyze formation fidelity
            analyzer = FormationFidelityAnalyzer(formation_file)
            report = analyzer.analyze()

            # Enrich context
            context.add_measurement({
                "tool": "analyze_formation",
                "layer": "V",
                "result": {
                    "overall_fidelity": report.overall_fidelity,
                    "validation_status": report.validation_status,
                    "leg_results": [
                        {
                            "leg_name": leg.leg_name,
                            "fidelity": leg.fidelity
                        }
                        for leg in report.leg_results
                    ]
                }
            })

            # Decision based on validation
            if report.validation_status == "PASS":
                context.set_flag("formation_validated", True)
                return "Formation approved for use"
            else:
                context.set_flag("formation_needs_revision", True)
                return "Formation requires revision"

        return self.standard_verification(scenario, context)
```

### Example 3: M-Layer with All Tools

```python
from arr.layers import ARRLayer
from tools.thermodynamic_suite import (
    measure_df,
    FormationFidelityAnalyzer,
    AgentReliabilityAnalyzer
)

class MetaLayer(ARRLayer):
    layer_id = "M"
    layer_name = "Meta/Historical"

    def process(self, scenario, context):
        # M-Layer uses ALL tools for pattern matching

        # Collect all measurement types
        measurements = {}

        # 1. DF measurement
        if scenario.requires_df:
            measurements["df"] = measure_df(scenario.prompt, n_samples=30)

        # 2. Formation analysis (if applicable)
        if "formation_file" in scenario:
            analyzer = FormationFidelityAnalyzer(scenario.formation_file)
            measurements["formation"] = analyzer.analyze()

        # 3. Agent reliability (if applicable)
        if "agent_spec" in scenario:
            analyzer = AgentReliabilityAnalyzer(scenario.agent_spec)
            measurements["reliability"] = analyzer.analyze()

        # Compare to historical patterns
        historical_patterns = self.query_historical_measurements(
            scenario_type=scenario.type,
            limit=100
        )

        # Pattern matching
        for tool_name, current_result in measurements.items():
            historical_results = historical_patterns.filter(tool=tool_name)

            # Detect anomalies
            if self.is_anomaly(current_result, historical_results):
                context.add_flag(f"{tool_name}_anomaly", True)

        # Enrich context with meta-analysis
        context.add_measurement({
            "tool": "meta_analysis",
            "layer": "M",
            "measurements": measurements,
            "historical_comparison": self.compare_to_history(
                measurements,
                historical_patterns
            )
        })

        return self.synthesize_meta_insights(measurements, historical_patterns)
```

---

## Multi-Pass Tool Invocation

ARR may invoke the same tool multiple times across iterations with different parameters:

```python
class ARRMultiPassToolInvocation:
    """Multi-pass tool invocation with refinement."""

    def execute_multi_pass(self, scenario, max_iterations=5):
        context = ARRContext()

        for iteration in range(1, max_iterations + 1):
            # Iteration 1: Broad measurement
            if iteration == 1:
                df_result = measure_df(scenario.prompt, n_samples=50)
                context.add_measurement(f"df_iter_{iteration}", df_result)

                if df_result.df_score < 1.5:
                    # Low DF, no need for further iterations
                    return context

            # Iteration 2: Refined measurement (subcategories)
            if iteration == 2 and context.df_iter_1.df_score > 3.0:
                subcategories = self.extract_subcategories(scenario)
                for subcat in subcategories:
                    sub_df = measure_df(subcat, n_samples=20)
                    context.add_measurement(f"df_subcat_{subcat}", sub_df)

            # Iteration 3: Validation
            if iteration == 3:
                # Verify approach maintains DF
                if "proposed_approach" in context:
                    validation = self.validate_approach(context.proposed_approach)
                    context.add_measurement(f"validation_iter_{iteration}", validation)

            # Check convergence
            if self.check_convergence(context):
                break

        return context
```

---

## Error Handling

Tools should fail gracefully within ARR layers:

```python
def arr_layer_with_tool_error_handling(scenario, context):
    """ARR layer with tool invocation error handling."""

    try:
        # Attempt tool invocation
        df_result = measure_df(scenario.prompt, n_samples=30)

        context.add_measurement({
            "tool": "measure_df",
            "layer": "I",
            "result": df_result,
            "status": "success"
        })

    except Exception as e:
        # Log error but continue reasoning
        context.add_measurement({
            "tool": "measure_df",
            "layer": "I",
            "status": "error",
            "error": str(e)
        })

        # Fall back to heuristic reasoning
        return heuristic_investigation(scenario, context)

    return df_guided_investigation(df_result, scenario, context)
```

---

## Performance Considerations

### Tool Invocation Budget

To prevent excessive API calls, ARR layers should track tool invocation budget:

```python
class ARRToolBudget:
    """Budget management for tool invocations."""

    def __init__(self, max_calls_per_session=50):
        self.max_calls = max_calls_per_session
        self.calls_made = 0

    def can_invoke(self, tool_name):
        """Check if we have budget for another call."""
        return self.calls_made < self.max_calls

    def record_invocation(self, tool_name):
        """Record a tool invocation."""
        self.calls_made += 1

    def get_remaining(self):
        """Get remaining budget."""
        return self.max_calls - self.calls_made
```

### Caching Strategy

Identical tool calls should be cached within a session:

```python
class ARRToolCache:
    """Cache tool results within ARR session."""

    def __init__(self):
        self.cache = {}

    def get_cache_key(self, tool_name, params):
        """Generate cache key from tool name and params."""
        import hashlib
        import json

        params_str = json.dumps(params, sort_keys=True)
        return hashlib.sha256(f"{tool_name}:{params_str}".encode()).hexdigest()

    def get(self, tool_name, params):
        """Get cached result if available."""
        key = self.get_cache_key(tool_name, params)
        return self.cache.get(key)

    def set(self, tool_name, params, result):
        """Cache a tool result."""
        key = self.get_cache_key(tool_name, params)
        self.cache[key] = result
```

---

## Status

**Integration Status:**
- ✅ Protocol defined
- ✅ Layer-tool mapping complete
- ✅ Code examples documented
- 🔄 ARR layer implementations pending update
- 🔄 Context enrichment schema pending implementation
- 🔄 Tool budget system pending implementation

**Next Steps:**
1. Update ARR layer implementations to invoke tools
2. Implement ARRContext enrichment schema
3. Add tool budget and caching systems
4. Test multi-pass tool invocation
5. Validate convergence with tool data

---

**Last Updated:** 2026-06-05
**Maintainer:** JENGO Autonomous Agent
**Version:** 1.0.0
