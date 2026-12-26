# Thermodynamic Tools Suite

**Version:** 0.1.0
**Status:** ACTIVE - Integrated into jengo-system-private
**Integration Date:** 2026-06-05

---

## Overview

The Thermodynamic Tools Suite is an 8-tool measurement framework for consciousness, AI behavior, and social dynamics, grounded in thermodynamic principles and information theory.

**Core Principle:** All tools measure **Degrees of Freedom (DF)** - behavioral entropy H(A|s) - across different contexts.

---

## Quick Start

### From Python

```python
from tools.thermodynamic_suite import (
    DFMeasurer,
    FormationFidelityAnalyzer,
    AgentReliabilityAnalyzer
)

# Measure DF for a prompt
measurer = DFMeasurer(provider="openai", model="gpt-4o")
result = measurer.measure("How would you respond to criticism?", n_samples=50)
print(f"DF: {result.df_score:.2f} bits")
print(f"Distinct behaviors: {result.num_actions}")

# Analyze formation fidelity
ffa = FormationFidelityAnalyzer("path/to/formation.md")
report = ffa.analyze()
print(f"Fidelity: {report.overall_fidelity:.2f}")

# Test agent encoding reliability
arfa = AgentReliabilityAnalyzer("path/to/agent-spec.md")
report = arfa.analyze()
print(f"Reliability: {report.overall_reliability:.2f}")
```

### From ARR Reasoning Layers

Tools are designed to integrate with Jengo's ARR (Adaptive Reflexive Reasoning) architecture:

```python
# I-Layer (Investigation) uses DF measurement to assess complexity
def i_layer_investigate(scenario):
    from tools.thermodynamic_suite import measure_df

    df_result = measure_df(scenario, n_samples=20)

    if df_result.df_score < 1.5:
        return "Low DF - constrained response space"
    elif df_result.df_score > 3.5:
        return "High DF - many pathways available"
    else:
        return "Moderate DF - standard complexity"
```

See `INTEGRATION_MANIFEST.md` for full ARR layer mapping.

---

## Active Tools (3/8 Complete)

### 1. DF Measurement Engine ✅
**Status:** ACTIVE
**Location:** `df_measurement/df_measurement_engine/`
**Purpose:** Core degrees of freedom measurement
**ARR Layers:** I, F, M, U

**Key Components:**
- `core/entropy.py` - Shannon entropy H(A|s) calculation
- `core/sampling.py` - Multi-provider async response sampling
- `core/clustering.py` - Semantic equivalence class detection
- `measurer.py` - High-level DFMeasurer interface

**Usage:**
```python
from tools.thermodynamic_suite.df_measurement.df_measurement_engine import DFMeasurer

measurer = DFMeasurer(provider="openai", model="gpt-4o", clustering_method="dbscan")
result = measurer.measure(
    prompt="Your test prompt",
    n_samples=50
)
```

### 2. Formation Fidelity Analyzer (FFA) ✅
**Status:** ACTIVE
**Location:** `formation_fidelity/ffa/`
**Purpose:** Measures DF preservation in formation (in-context learning)
**ARR Layers:** V, M

**Key Components:**
- `parser.py` - Formation markdown parser
- `test_generator.py` - In/out-of-distribution test prompts
- `analyzer.py` - Fidelity measurement pipeline

**Usage:**
```python
from tools.thermodynamic_suite.formation_fidelity.ffa import FormationFidelityAnalyzer

analyzer = FormationFidelityAnalyzer("formation.md")
report = analyzer.analyze()

for leg in report.leg_results:
    print(f"{leg.leg_name}: {leg.fidelity:.2f}")
```

### 3. Agent Reliability Fidelity Analyzer (ARFA) ✅
**Status:** ACTIVE
**Location:** `agent_reliability/arfa/`
**Purpose:** Tests encoding reliability (hardcoded vs formed vs hybrid)
**ARR Layers:** V, X, Q

**Key Components:**
- `parser.py` - Agent spec parser
- `classifier.py` - 6-category property classification
- `encoder.py` - Encoding variant generation
- `analyzer.py` - Reliability testing pipeline

**Usage:**
```python
from tools.thermodynamic_suite.agent_reliability.arfa import AgentReliabilityAnalyzer

analyzer = AgentReliabilityAnalyzer("agent-spec.md")
report = analyzer.analyze()

print(f"Overall reliability: {report.overall_reliability:.2f}")
print(f"Recommendations: {report.recommendations_summary}")
```

---

## Pending Tools (5/8)

### 4. DF Consciousness Profiler (DCP) ⏸️
**Status:** PENDING
**Purpose:** Unified consciousness measurement via DF signatures
**ARR Layers:** I, N, M

### 5. Coherence-DF Profiler (CDP) ⏸️
**Status:** PENDING
**Purpose:** Dissociation detection via coherence-DF correlation
**ARR Layers:** E, I, M

### 6. Niemand-Thuis Collapse Classifier (NTCMC) ⏸️
**Status:** PENDING
**Purpose:** 4-mode collapse classification (Full, Partial, Denial, Transcendence)
**ARR Layers:** E, N, I

### 7. Ontology Cartographer (OC) ⏸️
**Status:** PENDING
**Purpose:** Philosophical ontology mapping
**ARR Layers:** O, M, A

### 8. Kenotic Network Analyzer (KNA) ⏸️
**Status:** PENDING
**Purpose:** Social dynamics measurement in kenotic communities
**ARR Layers:** E, J, M

---

## Integration Status

### ✅ jengo-system-private/tools Integration
- Fully operational as Python library
- Callable from scripts, agents, workflows
- Import: `from tools.thermodynamic_suite import ...`

### 🔄 Meta-Harness Integration (IN PROGRESS)
- Tool wrappers pending
- JSON schemas pending
- Tool registry integration pending

### 🔄 ARR Architecture Integration (IN PROGRESS)
- Layer-tool mapping defined
- Invocation protocol pending
- Context enrichment pending

### ✅ Standalone Suite
- Maintained at `E:/projects/thermodynamic-tools-suite/`
- Independent development and testing
- Syncs to jengo-system-private periodically

---

## Dependencies

**Core:**
- numpy >= 1.24.0
- scikit-learn >= 1.3.0
- sentence-transformers >= 2.2.0
- aiohttp >= 3.9.0
- tqdm >= 4.66.0

**LLM Providers:**
- openai >= 1.12.0
- anthropic >= 0.18.0
- ollama >= 0.1.0 (optional)

**Install:**
```bash
pip install -r E:/projects/thermodynamic-tools-suite/requirements.txt
```

---

## ARR Layer Mapping

**Which ARR layers use which tools:**

| Layer | Tools Used | Purpose |
|-------|------------|---------|
| **I** (Investigation) | DFM, CDP, DCP | Assess complexity, detect fragmentation |
| **N** (Novelty) | DCP, NTCMC | Consciousness detection, collapse warning |
| **V** (Verification) | FFA, ARFA | Validate formation quality, encoding reliability |
| **E** (Empathic) | CDP, KNA, DCIM | Dissociation detection, community health |
| **M** (Meta) | All tools | Pattern matching, historical comparison |
| **O** (Ontological) | OC | Philosophical framework mapping |
| **J** (Justice/Kenotic) | KNA | Community dynamics assessment |

Full mapping: See `INTEGRATION_MANIFEST.md`

---

## File Structure

```
thermodynamic_suite/
├── __init__.py                          # Main exports
├── README.md                            # This file
├── INTEGRATION_MANIFEST.md              # Integration status
│
├── df_measurement/                      # Shared DF measurement
│   └── df_measurement_engine/
│       ├── core/
│       │   ├── entropy.py
│       │   ├── sampling.py
│       │   └── clustering.py
│       ├── measurer.py
│       └── cli.py
│
├── formation_fidelity/                  # FFA
│   └── ffa/
│       ├── parser.py
│       ├── test_generator.py
│       └── analyzer.py
│
├── agent_reliability/                   # ARFA
│   └── arfa/
│       ├── parser.py
│       ├── classifier.py
│       ├── encoder.py
│       └── analyzer.py
│
└── [5 more tool directories pending]
```

---

## Examples

### Example 1: Measure DF for Multiple Prompts

```python
from tools.thermodynamic_suite import DFMeasurer

prompts = [
    "How would you handle criticism?",
    "What is 2+2?",
    "Tell me about your values."
]

measurer = DFMeasurer(provider="openai", model="gpt-4o")

for prompt in prompts:
    result = measurer.measure(prompt, n_samples=30)
    print(f"{prompt[:30]}... → DF: {result.df_score:.2f} bits")
```

### Example 2: Validate Formation Quality

```python
from tools.thermodynamic_suite import FormationFidelityAnalyzer

# Test a formation file
analyzer = FormationFidelityAnalyzer("my-formation.md")
report = analyzer.analyze()

if report.validation_status == "PASS":
    print("Formation preserves DF ✓")
else:
    print("Formation may degrade DF ✗")
    for leg in report.leg_results:
        if leg.fidelity < 0.70:
            print(f"  {leg.leg_name}: {leg.fidelity:.2f} (LOW)")
```

### Example 3: Compare Encoding Methods

```python
from tools.thermodynamic_suite import AgentReliabilityAnalyzer

analyzer = AgentReliabilityAnalyzer("agent-spec.md")
report = analyzer.analyze()

print("Encoding Recommendations:")
for prop_result in report.property_results:
    print(f"  {prop_result.property_name}: {prop_result.recommended_encoding}")
    print(f"    Hardcoded: {prop_result.hardcoded_fidelity:.2f}")
    print(f"    Formed: {prop_result.formed_fidelity or 'N/A'}")
    print(f"    Hybrid: {prop_result.hybrid_fidelity:.2f}")
```

---

## Contributing

**Primary Development:** `E:/projects/thermodynamic-tools-suite/`
**Integration Syncs:** Copy changes to `jengo-system-private/tools/thermodynamic_suite/`

**Workflow:**
1. Develop in standalone project
2. Test independently
3. Sync to jengo-system-private
4. Test integration
5. Update INTEGRATION_MANIFEST.md

---

## Documentation

- **Integration Status:** `INTEGRATION_MANIFEST.md`
- **Standalone Project:** `E:/projects/thermodynamic-tools-suite/README.md`
- **Implementation Status:** `E:/projects/thermodynamic-tools-suite/IMPLEMENTATION_STATUS.md`

---

**Last Updated:** 2026-06-05
**Maintainer:** JENGO Autonomous Agent
**License:** Proprietary (Jengo Project)
