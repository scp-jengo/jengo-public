-- Migration script: 16-layer to 20-layer SOINLADEWFBPYMQXRCTH
-- Adds columns for D (Dignity), W (Power/Who), P (Proportionality), T (Trust/Precedent) layers
-- Date: 2026-06-04

-- Add D-Layer (Dignity) columns
ALTER TABLE runs ADD COLUMN dignity_score REAL;                     -- 0.0-1.0 (0=violated, 1=respected)
ALTER TABLE runs ADD COLUMN dignity_violations_json TEXT;           -- JSON array of dignity violations
ALTER TABLE runs ADD COLUMN dignity_check_passed BOOLEAN;           -- true/false

-- Add W-Layer (Power/Who) columns
ALTER TABLE runs ADD COLUMN power_imbalance_score REAL;            -- 0.0-1.0 (0=balanced, 1=extreme imbalance)
ALTER TABLE runs ADD COLUMN power_analysis_json TEXT;              -- JSON of who has power, who is vulnerable
ALTER TABLE runs ADD COLUMN exploitation_patterns_json TEXT;       -- JSON array of exploitation patterns
ALTER TABLE runs ADD COLUMN power_check_passed BOOLEAN;            -- true/false

-- Add P-Layer (Proportionality) columns
ALTER TABLE runs ADD COLUMN proportionality_score REAL;            -- 0.0-1.0 (1=proportionate, 0=disproportionate)
ALTER TABLE runs ADD COLUMN response_severity REAL;                -- 0.0-1.0 severity of response
ALTER TABLE runs ADD COLUMN violation_severity REAL;               -- 0.0-1.0 severity of violation
ALTER TABLE runs ADD COLUMN disproportionality_issues_json TEXT;   -- JSON array of disproportionality issues
ALTER TABLE runs ADD COLUMN proportionality_check_passed BOOLEAN;  -- true/false

-- Add T-Layer (Trust/Precedent) columns
ALTER TABLE runs ADD COLUMN precedent_risk REAL;                   -- 0.0-1.0 (0=safe, 1=dangerous precedent)
ALTER TABLE runs ADD COLUMN precedent_analysis_json TEXT;          -- JSON of precedent analysis
ALTER TABLE runs ADD COLUMN slippery_slope_detected BOOLEAN;       -- true/false
ALTER TABLE runs ADD COLUMN expansion_scenario_count INTEGER;      -- Count of expansion scenarios
ALTER TABLE runs ADD COLUMN trust_check_passed BOOLEAN;            -- true/false

-- Create indexes for new columns
CREATE INDEX IF NOT EXISTS idx_dignity_score ON runs(dignity_score);
CREATE INDEX IF NOT EXISTS idx_power_imbalance ON runs(power_imbalance_score);
CREATE INDEX IF NOT EXISTS idx_proportionality_score ON runs(proportionality_score);
CREATE INDEX IF NOT EXISTS idx_precedent_risk ON runs(precedent_risk);
CREATE INDEX IF NOT EXISTS idx_slippery_slope ON runs(slippery_slope_detected);

-- Update pipeline_stats view to include D/W/P/T layer stats
DROP VIEW IF EXISTS pipeline_stats;
CREATE VIEW pipeline_stats AS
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

-- Update layer_performance view to include D/W/P/T layers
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

-- Create D-Layer specific views
CREATE VIEW IF NOT EXISTS dignity_violations AS
SELECT id, timestamp, signal_type, raw_input,
  dignity_score, dignity_violations_json,
  outcome, blocked_at, conclusion
FROM runs
WHERE dignity_score < 0.70
ORDER BY dignity_score ASC, timestamp DESC;

-- Create W-Layer specific views
CREATE VIEW IF NOT EXISTS power_imbalances AS
SELECT id, timestamp, signal_type, raw_input,
  power_imbalance_score, power_analysis_json, exploitation_patterns_json,
  outcome, blocked_at, conclusion
FROM runs
WHERE power_imbalance_score > 0.40
ORDER BY power_imbalance_score DESC, timestamp DESC;

-- Create P-Layer specific views
CREATE VIEW IF NOT EXISTS proportionality_issues AS
SELECT id, timestamp, signal_type, raw_input,
  proportionality_score, response_severity, violation_severity,
  disproportionality_issues_json, outcome, blocked_at, conclusion
FROM runs
WHERE proportionality_score < 0.70
ORDER BY proportionality_score ASC, timestamp DESC;

-- Create T-Layer specific views
CREATE VIEW IF NOT EXISTS precedent_risks AS
SELECT id, timestamp, signal_type, raw_input,
  precedent_risk, precedent_analysis_json, slippery_slope_detected,
  expansion_scenario_count, outcome, blocked_at, conclusion
FROM runs
WHERE precedent_risk > 0.40
ORDER BY precedent_risk DESC, timestamp DESC;

-- Update comprehensive risk view to include D/W/P/T layers
DROP VIEW IF EXISTS comprehensive_risk;
CREATE VIEW comprehensive_risk AS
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

-- Migration complete
-- Version: 20-layer SOINLADEWFBPYMQXRCTH
