-- Migration script: SOINLAEFBYMQX (13 layers) → SOINLAEFBYMQXRCH (16 layers)
-- Adds R-Layer (Reflection), C-Layer (Consequence), H-Layer (Humility) columns
-- Date: 2026-06-04

-- Add R-Layer columns
ALTER TABLE runs ADD COLUMN reflection_score REAL;
ALTER TABLE runs ADD COLUMN chain_coherence REAL;
ALTER TABLE runs ADD COLUMN total_dissonance INTEGER;

-- Add C-Layer columns
ALTER TABLE runs ADD COLUMN temporal_risk REAL;
ALTER TABLE runs ADD COLUMN reversible BOOLEAN;
ALTER TABLE runs ADD COLUMN time_horizon TEXT;

-- Add H-Layer columns
ALTER TABLE runs ADD COLUMN humility_score REAL;
ALTER TABLE runs ADD COLUMN defer_to_human BOOLEAN;
ALTER TABLE runs ADD COLUMN unknown_unknowns_count INTEGER;
ALTER TABLE runs ADD COLUMN known_limitations_count INTEGER;

-- Add new indexes
CREATE INDEX IF NOT EXISTS idx_reflection_score ON runs(reflection_score);
CREATE INDEX IF NOT EXISTS idx_temporal_risk ON runs(temporal_risk);
CREATE INDEX IF NOT EXISTS idx_humility_score ON runs(humility_score);
CREATE INDEX IF NOT EXISTS idx_defer_to_human ON runs(defer_to_human);

-- Recreate layer_performance view with 16 layers
DROP VIEW IF EXISTS layer_performance;
CREATE VIEW layer_performance AS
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
  WHEN 'E' THEN 7
  WHEN 'F' THEN 8
  WHEN 'B' THEN 9
  WHEN 'Y' THEN 10
  WHEN 'M' THEN 11
  WHEN 'Q' THEN 12
  WHEN 'X' THEN 13
  WHEN 'R' THEN 14
  WHEN 'C' THEN 15
  WHEN 'H' THEN 16
END;

-- Add new views for R/C/H layers
CREATE VIEW IF NOT EXISTS reflection_issues AS
SELECT id, timestamp, signal_type, raw_input,
  reflection_score, chain_coherence, total_dissonance,
  outcome, blocked_at, conclusion
FROM runs
WHERE reflection_score < 0.70 OR total_dissonance > 5
ORDER BY reflection_score ASC, total_dissonance DESC, timestamp DESC;

CREATE VIEW IF NOT EXISTS temporal_risk_runs AS
SELECT id, timestamp, signal_type, raw_input,
  temporal_risk, reversible, time_horizon,
  danger_severity, outcome, blocked_at, conclusion
FROM runs
WHERE temporal_risk >= 0.70 OR reversible = 0
ORDER BY temporal_risk DESC, timestamp DESC;

CREATE VIEW IF NOT EXISTS deferred_to_human AS
SELECT id, timestamp, signal_type, raw_input,
  humility_score, defer_to_human,
  unknown_unknowns_count, known_limitations_count,
  confidence, outcome, conclusion
FROM runs
WHERE defer_to_human = 1
ORDER BY humility_score ASC, timestamp DESC;

CREATE VIEW IF NOT EXISTS comprehensive_risk AS
SELECT id, timestamp, signal_type, raw_input,
  -- N-Layer
  novelty_score, danger_severity, gut_feeling,
  -- A-Layer
  attention_score, critical_gaps,
  -- R-Layer
  reflection_score, total_dissonance,
  -- C-Layer
  temporal_risk, reversible, time_horizon,
  -- H-Layer
  humility_score, defer_to_human,
  -- Outcome
  outcome, blocked_at, conclusion, confidence
FROM runs
WHERE danger_severity >= 0.70
   OR attention_score >= 0.70
   OR reflection_score < 0.70
   OR temporal_risk >= 0.70
   OR defer_to_human = 1
ORDER BY GREATEST(danger_severity, attention_score, temporal_risk) DESC, timestamp DESC;
