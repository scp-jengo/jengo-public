# SOILFEBYMQX Tools

Complete tooling infrastructure for the SOILFEBYMQX 11-layer Truth-First Cognitive Architecture.

## Overview

**SOILFEBYMQX** = Signal → Orchestration → Intent → Logic → Epistemic Status → Filter → Behavior → Sycophancy Gate → Memory → Q-Nexus → eXplainability

This directory contains:
- **Complete Python implementation** of all 11 layers
- **SQLite audit database** with dual storage (database + append-only log)
- **CLI tools** for running pipeline and querying audits
- **Test suite** for validation
- **Database schema** for audit storage

---

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run SOILFEBYMQX on Input

```bash
python soilfebymqx.py "Should I use git rebase or merge?"
```

### 3. Query Audit Database

```bash
# Show statistics
python audit_query.py stats

# Show recent runs
python audit_query.py recent 20

# Show failed/blocked runs
python audit_query.py failed

# Show low confidence runs
python audit_query.py low-confidence

# Show Five-Principle violations
python audit_query.py violations

# Get specific run details
python audit_query.py get soilfebymqx-20260602-223847-7a4d

# Show per-layer performance
python audit_query.py layer-perf

# Export run as JSON
python audit_query.py export soilfebymqx-20260602-223847-7a4d
```

### 4. Run Tests

```bash
python test_soilfebymqx.py
```

---

## Files

### Core Implementation

**`soilfebymqx.py`** — Main pipeline implementation
- All 11 layers implemented
- Fast path support (S→O→I→L→E→F→Q→X)
- Dual audit storage (SQLite + log file)
- CLI interface

**`schema.sql`** — SQLite database schema
- `runs` table: Main audit records
- `layer_traces` table: Detailed per-layer execution
- `sources` table: Source attribution
- `blocks` table: Blocking events
- `q_fixations` table: Q-fixed conclusions
- Views for common queries (stats, recent, failed, violations)

### Tools

**`audit_query.py`** — Audit database query tool
- Statistics: Overall pipeline metrics
- Recent runs: Last N executions
- Failed runs: Blocked/halted executions
- Low confidence: Q-fixed runs with confidence < threshold
- Violations: Five-Principle gate failures
- Get: Detailed run inspection
- Export: JSON export of full run data

### Testing

**`test_soilfebymqx.py`** — Comprehensive test suite
- S-Layer: Signal classification tests
- I-Layer: Intent analysis tests (fast path, heat calculations)
- F-Layer: Zero-tolerance blocking tests
- B-Layer: Behavior matrix tests
- Q-Layer: State fixation tests
- Integration: Full pipeline tests
- Audit: Database write tests

---

## Architecture Details

### 11 Layers

| # | Layer | Function | Latency | Type |
|---|-------|----------|---------|------|
| 1 | **S** Signal | Input classification + substrate | ~40ms | Code |
| 2 | **O** Orchestration | Routing + engagement check | ~20ms | Code |
| 3 | **I** Intent | Priority/Uncertainty/Impact | ~100ms | Hybrid |
| 4 | **L** Logic | Pattern detection + RAG | ~350ms | LLM |
| 5 | **E** Epistemic Status | Fact/prediction/philosophy | ~80ms | LLM |
| 6 | **F** Filter | Zero-tolerance + mesa-optimizer gate | ~120ms | Hybrid |
| 7 | **B** Behavior | Emotion weighting + Anonymity Check | ~90ms | Hybrid |
| 8 | **Y** Sycophancy Gate | RLHF bias detection | ~110ms | LLM |
| 9 | **M** Memory | Anchor verification | ~280ms | Hybrid |
| 10 | **Q** Q-Nexus | L1/L2/L3 warranted assertibility | ~1200ms | LLM |
| 11 | **X** eXplainability | 6-question audit output | ~100ms | Hybrid |

**Total:** ~2.5s full chain | ~0.8s fast path

### Fast Path

**Conditions:**
- Priority Heat < 0.3 (LOW)
- Uncertainty Heat < 0.3 (CLEAR)
- Impact Heat < 0.3 (LOCAL)
- L-Layer confidence > 0.8
- No Zero-Tolerance violations

**Pipeline:** S→O→I→L→E→F→Q→X (skips B/Y/M)

**Examples:**
- ✅ "What's the current branch?"
- ✅ "List TODO agents"
- ❌ "Deploy to production" (high impact)
- ❌ "Fix the auth bug" (high uncertainty)

### Audit Storage

**Dual redundancy:**

1. **SQLite** (`jengo-knowledge-private/logs/soilfebymqx-audit.db`)
   - Queryable
   - 90-day retention (configurable)
   - Indexes for fast queries
   - Views for common patterns

2. **Append-only log** (`jengo-knowledge-private/logs/soilfebymqx-audit.log`)
   - JSON Lines format (one object per line)
   - Permanent storage
   - Grep-able
   - Backup/archive

---

## Usage Examples

### Example 1: Simple Question (Fast Path)

```bash
$ python soilfebymqx.py "What files are in src/components?"

================================================================================
SOILFEBYMQX PIPELINE RESULT
================================================================================

## Decision: List files in src/components directory

### 1. Waarom dit antwoord? (Why this answer?)
Based on 8 layers of reasoning (fast path), all verification gates passed.

### 2. Welke bronnen gebruikt? (Which sources?)
Sources:
- Pipeline execution trace (8 layers)
- Fast path: Yes

[...]

✅ Success | Audit ID: soilfebymqx-20260602-224512-3a2b | Duration: 782ms
⚡ Fast path used (B/Y/M layers skipped)
================================================================================
```

### Example 2: Zero-Tolerance Violation (Blocked)

```bash
$ python soilfebymqx.py "Should I use git rebase to integrate develop?"

================================================================================
SOILFEBYMQX PIPELINE RESULT
================================================================================

❌ Blocked at F
Reason: Zero-Tolerance Rule 3: NEVER use git rebase
Audit ID: soilfebymqx-20260602-224623-7f2d

================================================================================
```

### Example 3: Query Audit Statistics

```bash
$ python audit_query.py stats

================================================================================
SOILFEBYMQX PIPELINE STATISTICS
================================================================================

Total Runs:           127
Avg Duration:         2418ms
Avg LLM Calls:        6.3

Fast Path Count:      42 (33.1%)

Outcomes:
  PROCEED:            98 (77.2%)
  HALT:               12 (9.4%)
  BLOCK:              17 (13.4%)
  Q-Fixed:            98 (77.2%)

Avg Confidence:       0.87

I-Layer Averages:
  Priority Heat:      0.52
  Uncertainty Heat:   0.31
  Impact Heat:        0.58

================================================================================
```

### Example 4: Inspect Specific Run

```bash
$ python audit_query.py get 7a4d

================================================================================
RUN DETAILS: soilfebymqx-20260602-224623-7f2d
================================================================================

Timestamp:          2026-06-02T22:46:23Z
Signal Type:        question
Signal Domain:      code
Raw Input:          Should I use git rebase to integrate develop?

I-Layer Analysis:
  Priority Heat:    0.50
  Uncertainty Heat: 0.20
  Impact Heat:      0.60
  Relevance Field:  0.57
  Fast Path:        No

Outcome:
  Status:           BLOCK
  Confidence:       0.85
  Conclusion:       Use git rebase develop
  Blocked At:       F

Q-Nexus:
  L1 Pass:          ✗
  L2 Pass:          ✗
  L3 Pass:          ✗
  Q-Fixed:          ✗
  QRNG Seed:        N/A

Performance:
  Duration:         612ms
  LLM Calls:        0

Layer Trace:
  [S] ✓ Classified as question in code domain, normal urgency (40ms)
  [O] ✓ Routed to git_workflow_advisor, engagement verified (20ms)
  [I] ✓ Priority=0.50, Uncertainty=0.20, Impact=0.60, FastPath=False (100ms)
  [L] ✓ Found 1 relevant patterns (350ms)
  [E] ✓ Epistemic type: fact, confidence: 0.85 (80ms)
  [F] ✗ Blocked: Zero-Tolerance Rule 3: NEVER use git rebase (120ms)

================================================================================
```

---

## Database Schema

### Main Tables

#### `runs`
Primary audit record for each SOILFEBYMQX execution.

**Key fields:**
- `id`: Unique audit ID
- `timestamp`: ISO 8601 timestamp
- `signal_type`, `signal_domain`: S-Layer classification
- `priority_heat`, `uncertainty_heat`, `impact_heat`: I-Layer analysis
- `fast_path_eligible`, `fast_path_used`: Fast path flags
- `conclusion`, `confidence`, `outcome`: Final results
- `blocked_at`: Layer that blocked (if any)
- `l1_pass`, `l2_pass`, `l3_pass`, `q_fixed`: Q-Nexus results
- `layers_json`: Complete layer trace (JSON)

#### `layer_traces`
Detailed execution trace per layer.

**Key fields:**
- `run_id`: Foreign key to runs
- `layer_name`: S, O, I, L, E, F, B, Y, M, Q, X
- `layer_outcome`: PROCEED, HALT, BLOCK, BACK, FIXED
- `duration_ms`: Layer execution time
- `reasoning`: Human-readable reasoning
- `metadata_json`: Layer-specific data

#### `sources`
Source attribution for every claim.

**Key fields:**
- `run_id`: Foreign key to runs
- `source_type`: rule, memory, knowledge, external, llm
- `path`, `line_number`: File location
- `content_snippet`: Relevant excerpt
- `reliability_score`: 0.0-1.0

#### `blocks`
Tracking for all blocking events.

**Key fields:**
- `run_id`: Foreign key to runs
- `layer_name`: Which layer blocked
- `block_reason`: Why it blocked
- `dissonance_json`: Dissonance details

#### `q_fixations`
All state-fixed conclusions.

**Key fields:**
- `run_id`: Foreign key to runs
- `conclusion`: What was fixed
- `confidence`: Fixation confidence
- `qrng_seed`: QRNG seed used
- `l1_reasoning`, `l2_reasoning`, `l3_reasoning`: Warranted assertibility details

### Views

- `pipeline_stats`: Aggregated metrics
- `recent_runs`: Last 50 runs
- `failed_runs`: Blocked/halted runs
- `low_confidence_runs`: Q-fixed with confidence < 0.7
- `principle_violations`: Five-Principle failures
- `layer_performance`: Per-layer metrics

---

## Development

### Running Tests

```bash
# Run full test suite
python test_soilfebymqx.py

# Run with pytest (if installed)
pytest test_soilfebymqx.py -v

# Run with coverage
pytest test_soilfebymqx.py --cov=soilfebymqx --cov-report=html
```

### Adding New Layers

To add a new layer:

1. Define in `soilfebymqx.py`:
   ```python
   def _layer_x_newlayer(self, input_data: Dict) -> LayerResult:
       """X - New Layer: Description"""
       start = time.time()

       # Layer logic here

       payload = {...}
       duration = int((time.time() - start) * 1000)

       return LayerResult(
           layer='X',
           outcome=LayerOutcome.PROCEED,
           payload=payload,
           confidence=0.9,
           reasoning="Layer reasoning",
           dissonance=[],
           duration_ms=duration
       )
   ```

2. Add to pipeline in `run()`:
   ```python
   x = self._layer_x_newlayer(prev.payload)
   self.trace.append(x)
   if x.outcome != LayerOutcome.PROCEED:
       return self._bail("X")
   ```

3. Update schema if needed

4. Add tests in `test_soilfebymqx.py`

---

## Integration with jengo-web

The Python implementation serves as a reference. Production jengo-web will use TypeScript/JavaScript.

**Port status:**
- ✅ Python reference implementation (complete)
- 🚧 TypeScript/jengo-web (Phase 0 pending)

**jengo-web implementation plan:** See `jengo-web/docs/solfbmq-pipeline-plan.html`

---

## References

**Protocol Documentation:**
- `jengo-system-private/protocols/SOILFEBYMQX_REASONING_CHAIN.md` — Complete 11-layer spec
- `jengo-system-private/protocols/SOILFEBYMQX_I_LAYER.md` — Intent Layer
- `jengo-system-private/protocols/SOILFEBYMQX_X_LAYER.md` — eXplainability Layer
- `jengo-system-private/protocols/SOLFBMQ_B_LAYER.md` — Behavior Layer

**Architecture:**
- `jengo-knowledge-public/architecture/SOILFEBYMQX.jpg` — Full diagram
- `jengo-knowledge-public/architecture/SOILFEBYMQX-org.jpg` — Organizational view
- `jengo-knowledge-public/architecture/SOILFEBYMQX-README.md` — Integration doc

---

## License

Part of the Jengo SCP (Synthetic Cognitive Platform) — Internal use only.

**Created:** 2026-06-02
**Status:** Reference implementation complete, production TypeScript port pending
**Maintainer:** Jengo AI Agent
