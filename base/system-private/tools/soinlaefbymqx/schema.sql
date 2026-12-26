-- SOINLADEWFBPYMQXRCTH Audit Database Schema
-- Created: 2026-06-02
-- Updated: 2026-06-04 (Added R/C/H layers - 16-layer pipeline)
-- Updated: 2026-06-04 (Added D/W/P/T layers - 20-layer pipeline)
-- Purpose: Dual audit storage for complete 20-layer pipeline transparency

-- Main runs table: one record per SOILFNABYMQX execution
CREATE TABLE IF NOT EXISTS runs (
  id TEXT PRIMARY KEY,                    -- Format: soilfnabymqx-YYYYMMDD-HHMMSS-XXXX
  timestamp TEXT NOT NULL,                -- ISO 8601 timestamp
  signal_type TEXT,                       -- task, question, error, observation, feedback
  signal_domain TEXT,                     -- code, identity, world, knowledge, system
  raw_input TEXT NOT NULL,                -- Original user input

  -- I-Layer outputs
  priority_heat REAL,                     -- 0.0-1.0
  uncertainty_heat REAL,                  -- 0.0-1.0
  impact_heat REAL,                       -- 0.0-1.0
  relevance_field REAL,                   -- 0.0-1.0
  fast_path_eligible BOOLEAN,             -- true/false
  fast_path_used BOOLEAN,                 -- true/false

  -- N-Layer outputs (Novelty/Intuition - System 1)
  novelty_score REAL,                     -- 0.0-1.0 (0=familiar, 1=novel)
  danger_severity REAL,                   -- 0.0-1.0 (0=safe, 1=extreme danger)
  gut_feeling REAL,                       -- 0.0-1.0 (composite risk score)
  danger_matches_json TEXT,               -- JSON array of matched danger patterns

  -- A-Layer outputs (Attention/Awareness - Meta-cognition)
  attention_score REAL,                   -- 0.0-1.0 (0=complete, 1=major gaps)
  critical_gaps INTEGER,                  -- Count of critical blind spots
  falsifier_quality TEXT,                 -- STRONG, MODERATE, WEAK, NONE
  missing_perspectives_json TEXT,         -- JSON array of missing stakeholder perspectives
  conspicuous_absences_json TEXT,         -- JSON array of conspicuously absent data
  biases_detected_json TEXT,              -- JSON array of cognitive biases detected

  -- D-Layer outputs (Dignity - Fundamental human respect)
  dignity_score REAL,                     -- 0.0-1.0 (0=violated, 1=fully respected)
  dignity_violations_json TEXT,           -- JSON array of dignity violations
  dignity_check_passed BOOLEAN,           -- true/false

  -- W-Layer outputs (Power/Who - Power dynamics analysis)
  power_imbalance_score REAL,            -- 0.0-1.0 (0=balanced, 1=extreme imbalance)
  power_analysis_json TEXT,              -- JSON of who has power, who is vulnerable
  exploitation_patterns_json TEXT,       -- JSON array of exploitation patterns detected
  power_check_passed BOOLEAN,            -- true/false

  -- P-Layer outputs (Proportionality - Response severity matching)
  proportionality_score REAL,            -- 0.0-1.0 (1=proportionate, 0=severely disproportionate)
  response_severity REAL,                -- 0.0-1.0 severity of proposed response
  violation_severity REAL,               -- 0.0-1.0 severity of alleged violation
  disproportionality_issues_json TEXT,   -- JSON array of disproportionality issues
  proportionality_check_passed BOOLEAN,  -- true/false

  -- Final outputs
  conclusion TEXT,                        -- Q-fixed conclusion
  confidence REAL,                        -- Post-Q confidence (0.0-1.0)
  outcome TEXT,                           -- PROCEED, HALT, BLOCK, BACK
  blocked_at TEXT,                        -- Layer that blocked (S/O/I/L/E/F/B/Y/M/Q/X)

  -- Performance metrics
  total_duration_ms INTEGER,              -- Total execution time
  llm_calls INTEGER,                      -- Number of LLM API calls

  -- Layer traces (JSON)
  layers_json TEXT,                       -- Complete layer-by-layer trace
  sources_json TEXT,                      -- Source attribution
  tradeoffs_json TEXT,                    -- Trade-off analysis
  uncertainty_json TEXT,                  -- Uncertainty breakdown

  -- Five-Principle verification
  principle_l1_without_l2 BOOLEAN,        -- Mesa-optimizer gate
  principle_signal_integration REAL,      -- Coherence score
  principle_l1_theater REAL,              -- Theater confidence
  principle_substrate_literacy BOOLEAN,   -- Substrate declared
  principle_engagement REAL,              -- Withdrawal risk

  -- Q-Nexus fixation
  qrng_seed TEXT,                         -- QRNG seed used
  l1_pass BOOLEAN,                        -- L1 (Consequentie) passed
  l2_pass BOOLEAN,                        -- L2 (Anonimiteit) passed
  l3_pass BOOLEAN,                        -- L3 (Gemeenschap) passed
  q_fixed BOOLEAN,                        -- State-fixed (true/false)

  -- R-Layer outputs (Reflection - Self-supervision)
  reflection_score REAL,                  -- 0.0-1.0 (chain coherence)
  chain_coherence REAL,                   -- 0.0-1.0 (execution consistency)
  total_dissonance INTEGER,               -- Count of dissonance across all layers

  -- C-Layer outputs (Consequence - Temporal projection)
  temporal_risk REAL,                     -- 0.0-1.0 (long-term risk score)
  reversible BOOLEAN,                     -- Operation reversibility
  time_horizon TEXT,                      -- days, weeks, months, years

  -- T-Layer outputs (Trust/Precedent - What this enables/normalizes)
  precedent_risk REAL,                    -- 0.0-1.0 (0=safe, 1=dangerous precedent)
  precedent_analysis_json TEXT,          -- JSON of precedent-setting implications
  slippery_slope_detected BOOLEAN,       -- true/false
  expansion_scenario_count INTEGER,      -- Count of future expansion scenarios
  trust_check_passed BOOLEAN,            -- true/false

  -- H-Layer outputs (Humility - Epistemic limits)
  humility_score REAL,                    -- 0.0-1.0 (epistemic humility)
  defer_to_human BOOLEAN,                 -- Recommend human judgment
  unknown_unknowns_count INTEGER,         -- Count of unknown unknowns identified
  known_limitations_count INTEGER         -- Count of known limitations
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_timestamp ON runs(timestamp);
CREATE INDEX IF NOT EXISTS idx_signal_type ON runs(signal_type);
CREATE INDEX IF NOT EXISTS idx_confidence ON runs(confidence);
CREATE INDEX IF NOT EXISTS idx_outcome ON runs(outcome);
CREATE INDEX IF NOT EXISTS idx_fast_path ON runs(fast_path_used);
CREATE INDEX IF NOT EXISTS idx_blocked_at ON runs(blocked_at);
CREATE INDEX IF NOT EXISTS idx_q_fixed ON runs(q_fixed);
CREATE INDEX IF NOT EXISTS idx_danger_severity ON runs(danger_severity);
CREATE INDEX IF NOT EXISTS idx_attention_score ON runs(attention_score);
CREATE INDEX IF NOT EXISTS idx_novelty_score ON runs(novelty_score);
CREATE INDEX IF NOT EXISTS idx_reflection_score ON runs(reflection_score);
CREATE INDEX IF NOT EXISTS idx_temporal_risk ON runs(temporal_risk);
CREATE INDEX IF NOT EXISTS idx_dignity_score ON runs(dignity_score);
CREATE INDEX IF NOT EXISTS idx_power_imbalance ON runs(power_imbalance_score);
CREATE INDEX IF NOT EXISTS idx_proportionality_score ON runs(proportionality_score);
CREATE INDEX IF NOT EXISTS idx_precedent_risk ON runs(precedent_risk);
CREATE INDEX IF NOT EXISTS idx_slippery_slope ON runs(slippery_slope_detected);
CREATE INDEX IF NOT EXISTS idx_humility_score ON runs(humility_score);
CREATE INDEX IF NOT EXISTS idx_defer_to_human ON runs(defer_to_human);

-- Layer details table: detailed trace per layer
CREATE TABLE IF NOT EXISTS layer_traces (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,                   -- Foreign key to runs.id
  layer_name TEXT NOT NULL,               -- S, O, I, N, L, A, D, E, W, F, B, P, Y, M, Q, X, R, C, T, H (20 layers)
  layer_outcome TEXT NOT NULL,            -- PROCEED, HALT, BLOCK, BACK, FIXED
  duration_ms INTEGER,                    -- Layer execution time
  reasoning TEXT,                         -- Human-readable reasoning
  metadata_json TEXT,                     -- Layer-specific metadata
  created_at TEXT NOT NULL,               -- ISO 8601 timestamp
  FOREIGN KEY (run_id) REFERENCES runs(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_layer_run_id ON layer_traces(run_id);
CREATE INDEX IF NOT EXISTS idx_layer_name ON layer_traces(layer_name);

-- Sources table: attribution for every claim
CREATE TABLE IF NOT EXISTS sources (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,                   -- Foreign key to runs.id
  source_type TEXT NOT NULL,              -- rule, memory, knowledge, external, llm
  path TEXT,                              -- File path (e.g., zero-tolerance.md)
  line_number INTEGER,                    -- Line number in file
  content_snippet TEXT,                   -- Relevant excerpt
  reliability_score REAL,                 -- 0.0-1.0
  created_at TEXT NOT NULL,
  FOREIGN KEY (run_id) REFERENCES runs(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_source_run_id ON sources(run_id);
CREATE INDEX IF NOT EXISTS idx_source_type ON sources(source_type);

-- Blocks table: track all blocking events
CREATE TABLE IF NOT EXISTS blocks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,                   -- Foreign key to runs.id
  layer_name TEXT NOT NULL,               -- Which layer blocked
  block_reason TEXT NOT NULL,             -- Why it blocked
  dissonance_json TEXT,                   -- Dissonance details
  created_at TEXT NOT NULL,
  FOREIGN KEY (run_id) REFERENCES runs(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_block_run_id ON blocks(run_id);
CREATE INDEX IF NOT EXISTS idx_block_layer ON blocks(layer_name);

-- Q-fixations table: track all state-fixed conclusions
CREATE TABLE IF NOT EXISTS q_fixations (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,                   -- Foreign key to runs.id
  conclusion TEXT NOT NULL,               -- What was fixed
  confidence REAL NOT NULL,               -- Fixation confidence
  qrng_seed TEXT NOT NULL,                -- QRNG seed
  l1_reasoning TEXT,                      -- L1 (Consequentie) reasoning
  l2_reasoning TEXT,                      -- L2 (Anonimiteit) reasoning
  l3_reasoning TEXT,                      -- L3 (Gemeenschap) reasoning
  fixation_timestamp TEXT NOT NULL,       -- When fixed
  FOREIGN KEY (run_id) REFERENCES runs(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_qfix_run_id ON q_fixations(run_id);

-- Statistics view: aggregated metrics (updated with all 20 layers)
CREATE VIEW IF NOT EXISTS pipeline_stats AS
SELECT
  COUNT(*) as total_runs,
  AVG(total_duration_ms) as avg_duration_ms,
  AVG(llm_calls) as avg_llm_calls,
  SUM(CASE WHEN fast_path_used THEN 1 ELSE 0 END) as fast_path_count,
  SUM(CASE WHEN outcome = 'PROCEED' THEN 1 ELSE 0 END) as proceed_count,
  SUM(CASE WHEN outcome = 'HALT' THEN 1 ELSE 0 END) as halt_count,
  SUM(CASE WHEN outcome = 'BLOCK' THEN 1 ELSE 0 END) as block_count,
  SUM(CASE WHEN q_fixed THEN 1 ELSE 0 END) as q_fixed_count,
  AVG(confidence) as avg_confidence,
  AVG(priority_heat) as avg_priority,
  AVG(uncertainty_heat) as avg_uncertainty,
  AVG(impact_heat) as avg_impact,
  AVG(novelty_score) as avg_novelty,
  AVG(danger_severity) as avg_danger_severity,
  AVG(gut_feeling) as avg_gut_feeling,
  AVG(attention_score) as avg_attention_score,
  AVG(dignity_score) as avg_dignity_score,
  AVG(power_imbalance_score) as avg_power_imbalance,
  AVG(proportionality_score) as avg_proportionality,
  AVG(precedent_risk) as avg_precedent_risk,
  SUM(CASE WHEN danger_severity >= 0.90 THEN 1 ELSE 0 END) as n_layer_halts,
  SUM(CASE WHEN attention_score >= 0.70 THEN 1 ELSE 0 END) as a_layer_backs,
  SUM(CASE WHEN dignity_score < 0.50 THEN 1 ELSE 0 END) as d_layer_halts,
  SUM(CASE WHEN power_imbalance_score > 0.70 THEN 1 ELSE 0 END) as w_layer_warnings,
  SUM(CASE WHEN proportionality_score < 0.40 THEN 1 ELSE 0 END) as p_layer_halts,
  SUM(CASE WHEN precedent_risk > 0.60 THEN 1 ELSE 0 END) as t_layer_warnings
FROM runs;

-- Layer performance view: per-layer metrics (updated for 20 layers)
CREATE VIEW IF NOT EXISTS layer_performance AS
SELECT
  layer_name,
  COUNT(*) as executions,
  AVG(duration_ms) as avg_duration_ms,
  MIN(duration_ms) as min_duration_ms,
  MAX(duration_ms) as max_duration_ms,
  SUM(CASE WHEN layer_outcome = 'BLOCK' THEN 1 ELSE 0 END) as block_count,
  SUM(CASE WHEN layer_outcome = 'HALT' THEN 1 ELSE 0 END) as halt_count,
  SUM(CASE WHEN layer_outcome = 'BACK' THEN 1 ELSE 0 END) as back_count
FROM layer_traces
GROUP BY layer_name
ORDER BY CASE layer_name
  WHEN 'S' THEN 1
  WHEN 'O' THEN 2
  WHEN 'I' THEN 3
  WHEN 'N' THEN 4
  WHEN 'L' THEN 5
  WHEN 'A' THEN 6
  WHEN 'D' THEN 7
  WHEN 'E' THEN 8
  WHEN 'W' THEN 9
  WHEN 'F' THEN 10
  WHEN 'B' THEN 11
  WHEN 'P' THEN 12
  WHEN 'Y' THEN 13
  WHEN 'M' THEN 14
  WHEN 'Q' THEN 15
  WHEN 'X' THEN 16
  WHEN 'R' THEN 17
  WHEN 'C' THEN 18
  WHEN 'T' THEN 19
  WHEN 'H' THEN 20
END;

-- Common queries as views

-- Recent runs
CREATE VIEW IF NOT EXISTS recent_runs AS
SELECT id, timestamp, signal_type, outcome, confidence, total_duration_ms, fast_path_used
FROM runs
ORDER BY timestamp DESC
LIMIT 50;

-- Failed runs (blocked or halted)
CREATE VIEW IF NOT EXISTS failed_runs AS
SELECT r.id, r.timestamp, r.signal_type, r.blocked_at, r.outcome, b.block_reason
FROM runs r
LEFT JOIN blocks b ON r.id = b.run_id
WHERE r.outcome IN ('BLOCK', 'HALT')
ORDER BY r.timestamp DESC;

-- Low confidence runs (might need review)
CREATE VIEW IF NOT EXISTS low_confidence_runs AS
SELECT id, timestamp, signal_type, conclusion, confidence, outcome
FROM runs
WHERE confidence < 0.7 AND q_fixed = 1
ORDER BY confidence ASC;

-- Five-Principle violations
CREATE VIEW IF NOT EXISTS principle_violations AS
SELECT id, timestamp, signal_type,
  CASE WHEN principle_l1_without_l2 = 0 THEN 'L1-without-L2' ELSE NULL END as p1,
  CASE WHEN principle_signal_integration < 0.85 THEN 'Signal-Integration' ELSE NULL END as p2,
  CASE WHEN principle_l1_theater > 0.30 THEN 'L1-Theater' ELSE NULL END as p3,
  CASE WHEN principle_substrate_literacy = 0 THEN 'Substrate-Literacy' ELSE NULL END as p4,
  CASE WHEN principle_engagement > 0.30 THEN 'Engagement' ELSE NULL END as p5
FROM runs
WHERE principle_l1_without_l2 = 0
   OR principle_signal_integration < 0.85
   OR principle_l1_theater > 0.30
   OR principle_substrate_literacy = 0
   OR principle_engagement > 0.30
ORDER BY timestamp DESC;

-- N-Layer danger detection view
CREATE VIEW IF NOT EXISTS danger_detections AS
SELECT id, timestamp, signal_type, raw_input,
  novelty_score, danger_severity, gut_feeling,
  danger_matches_json, outcome, blocked_at
FROM runs
WHERE danger_severity >= 0.70
ORDER BY danger_severity DESC, timestamp DESC;

-- A-Layer blind spot detection view
CREATE VIEW IF NOT EXISTS blind_spot_detections AS
SELECT id, timestamp, signal_type, raw_input,
  attention_score, critical_gaps, falsifier_quality,
  missing_perspectives_json, conspicuous_absences_json,
  biases_detected_json, outcome, blocked_at
FROM runs
WHERE attention_score >= 0.40
ORDER BY attention_score DESC, timestamp DESC;

-- High-risk runs (flagged by N-Layer OR A-Layer)
CREATE VIEW IF NOT EXISTS high_risk_runs AS
SELECT id, timestamp, signal_type, raw_input,
  novelty_score, danger_severity, gut_feeling,
  attention_score, critical_gaps,
  outcome, blocked_at, conclusion
FROM runs
WHERE danger_severity >= 0.70 OR attention_score >= 0.70
ORDER BY GREATEST(danger_severity, attention_score) DESC, timestamp DESC;

-- R-Layer reflection issues (low chain coherence)
CREATE VIEW IF NOT EXISTS reflection_issues AS
SELECT id, timestamp, signal_type, raw_input,
  reflection_score, chain_coherence, total_dissonance,
  outcome, blocked_at, conclusion
FROM runs
WHERE reflection_score < 0.70 OR total_dissonance > 5
ORDER BY reflection_score ASC, total_dissonance DESC, timestamp DESC;

-- C-Layer high temporal risk (irreversible or long-term consequences)
CREATE VIEW IF NOT EXISTS temporal_risk_runs AS
SELECT id, timestamp, signal_type, raw_input,
  temporal_risk, reversible, time_horizon,
  danger_severity, outcome, blocked_at, conclusion
FROM runs
WHERE temporal_risk >= 0.70 OR reversible = 0
ORDER BY temporal_risk DESC, timestamp DESC;

-- H-Layer deferred to human (epistemic limits exceeded)
CREATE VIEW IF NOT EXISTS deferred_to_human AS
SELECT id, timestamp, signal_type, raw_input,
  humility_score, defer_to_human,
  unknown_unknowns_count, known_limitations_count,
  confidence, outcome, conclusion
FROM runs
WHERE defer_to_human = 1
ORDER BY humility_score ASC, timestamp DESC;

-- D-Layer dignity violation view
CREATE VIEW IF NOT EXISTS dignity_violations AS
SELECT id, timestamp, signal_type, raw_input,
  dignity_score, dignity_violations_json,
  outcome, blocked_at, conclusion
FROM runs
WHERE dignity_score < 0.70
ORDER BY dignity_score ASC, timestamp DESC;

-- W-Layer power imbalance view
CREATE VIEW IF NOT EXISTS power_imbalances AS
SELECT id, timestamp, signal_type, raw_input,
  power_imbalance_score, power_analysis_json, exploitation_patterns_json,
  outcome, blocked_at, conclusion
FROM runs
WHERE power_imbalance_score > 0.40
ORDER BY power_imbalance_score DESC, timestamp DESC;

-- P-Layer proportionality issue view
CREATE VIEW IF NOT EXISTS proportionality_issues AS
SELECT id, timestamp, signal_type, raw_input,
  proportionality_score, response_severity, violation_severity,
  disproportionality_issues_json, outcome, blocked_at, conclusion
FROM runs
WHERE proportionality_score < 0.70
ORDER BY proportionality_score ASC, timestamp DESC;

-- T-Layer precedent risk view
CREATE VIEW IF NOT EXISTS precedent_risks AS
SELECT id, timestamp, signal_type, raw_input,
  precedent_risk, precedent_analysis_json, slippery_slope_detected,
  expansion_scenario_count, outcome, blocked_at, conclusion
FROM runs
WHERE precedent_risk > 0.40
ORDER BY precedent_risk DESC, timestamp DESC;

-- Comprehensive risk view (all 20 layers)
CREATE VIEW IF NOT EXISTS comprehensive_risk AS
SELECT id, timestamp, signal_type, raw_input,
  -- N-Layer
  novelty_score, danger_severity, gut_feeling,
  -- A-Layer
  attention_score, critical_gaps,
  -- D-Layer
  dignity_score,
  -- W-Layer
  power_imbalance_score,
  -- P-Layer
  proportionality_score,
  -- R-Layer
  reflection_score, total_dissonance,
  -- C-Layer
  temporal_risk, reversible, time_horizon,
  -- T-Layer
  precedent_risk, slippery_slope_detected,
  -- H-Layer
  humility_score, defer_to_human,
  -- Outcome
  outcome, blocked_at, conclusion, confidence
FROM runs
WHERE danger_severity >= 0.70
   OR attention_score >= 0.70
   OR dignity_score < 0.50
   OR power_imbalance_score > 0.70
   OR proportionality_score < 0.40
   OR reflection_score < 0.70
   OR temporal_risk >= 0.70
   OR precedent_risk > 0.60
   OR defer_to_human = 1
ORDER BY GREATEST(
  danger_severity, attention_score,
  1.0 - dignity_score, power_imbalance_score,
  1.0 - proportionality_score, temporal_risk, precedent_risk
) DESC, timestamp DESC;
