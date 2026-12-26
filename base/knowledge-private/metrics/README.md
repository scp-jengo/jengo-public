# Tool Metrics System - Week 1 Day 2-3

**Status:** ✅ COMPLETE
**Created:** 2026-04-05
**Phase:** 2 - Core AGI Features
**Priority:** P1

## Overview

The Tool Metrics System tracks performance, calculates ROI, and generates optimization recommendations for all Jengo tools and skills. This system enables continuous improvement through data-driven insights.

## Architecture

```
jengo-knowledge-private/
└── metrics/
    ├── tool-usage/
    │   ├── tool-performance-tracker.py    # Usage statistics
    │   ├── roi-calculator.py              # Value calculation
    │   └── optimization-suggester.py      # Improvement recommendations
    └── reports/
        ├── tool-metrics-YYYYMMDD-HHMMSS.json
        ├── roi-report-YYYYMMDD-HHMMSS.json
        ├── optimization-recommendations-YYYYMMDD-HHMMSS.json
        └── tool-usage-report.md            # Human-readable report
```

## Components

### 1. Tool Performance Tracker

**File:** `tool-usage/tool-performance-tracker.py`

Analyzes skills-usage-log.jsonl and calculates:
- Call frequency
- Success rate (percentage)
- Average duration (milliseconds)
- Estimated token cost

**Metrics Tracked:**
- Tools with >70% success rate (HIGH PERFORMERS)
- Tools called <5x in period (UNDERUTILIZED)
- Tools with >1000 tokens/call (EXPENSIVE)

**Usage:**
```bash
python tool-performance-tracker.py
```

**Output:** `reports/tool-metrics-YYYYMMDD-HHMMSS.json`

### 2. ROI Calculator

**File:** `tool-usage/roi-calculator.py`

Calculates return on investment for each tool:

**Formula:** ROI = (Value - Cost) / Cost × 100%

Where:
- **Value** = hours_saved_per_call × successful_calls
- **Cost** = hours_spent_per_call × total_calls

**Value Estimates:**
- Deployment tools: 0.5 hours (30 min saved)
- Implementation tools: 2.0 hours (automates coding)
- Intelligence tools: 3.0 hours (replaces research)
- Utility tools: 0.02-0.25 hours (5-15 min saved)

**Cost Estimates:**
- Expensive tools: 0.5 hours LLM time (expert-analysis, kaizen)
- Medium tools: 0.17 hours (reviews, deployments)
- Low-cost tools: 0.01-0.02 hours (status checks)

**Usage:**
```bash
python roi-calculator.py
```

**Output:** `reports/roi-report-YYYYMMDD-HHMMSS.json`

### 3. Optimization Suggester

**File:** `tool-usage/optimization-suggester.py`

Generates actionable recommendations:

**Suggestion Types:**
- **UNDERUTILIZATION** - High success rate, low usage
- **LOW_PERFORMANCE** - Success rate <70%
- **HIGH_COST** - Token usage >1000/call
- **NEGATIVE_ROI** - Cost exceeds value (CRITICAL)
- **LOW_ROI** - ROI <100% (barely profitable)
- **UNTAPPED_POTENTIAL** - Good tool, rarely used

**Priority Levels:**
- **CRITICAL** - Negative ROI tools (immediate action)
- **HIGH** - Low performance, underutilized high performers
- **MEDIUM** - High cost, low ROI
- **LOW** - Untapped potential

**Usage:**
```bash
python optimization-suggester.py
```

**Output:**
- `reports/optimization-recommendations-YYYYMMDD-HHMMSS.json` (machine-readable)
- `reports/tool-usage-report.md` (human-readable)

## Quick Start

Run all three tools in sequence:

```bash
cd /e/projects/jengo/jengo-knowledge-private/metrics/tool-usage

# 1. Generate performance metrics
python tool-performance-tracker.py

# 2. Calculate ROI
python roi-calculator.py

# 3. Generate recommendations
python optimization-suggester.py

# 4. View report
cat ../reports/tool-usage-report.md
```

## Integration with Dashboard

The Tool Metrics system integrates with the Jengo Dashboard (Week 1 Day 1):

**Integration Steps (Week 1 Day 4-5):**
1. Add metrics endpoints to dashboard API
2. Display tool usage charts in dashboard
3. Show ROI leaderboard
4. Display weekly recommendations
5. Real-time alerting for negative ROI tools

## Data Sources

**Primary:** `jengo-identity-private/state/skills-usage-log.jsonl`

Each entry contains:
```json
{
  "timestamp": "2026-03-22T19:25:57.371981",
  "skill": "deploy-dotnet-iis",
  "args": {"project": "test-app-11"},
  "outcome": "success",
  "error": null,
  "duration_ms": 13100,
  "notes": null
}
```

## Success Criteria

✅ **Complete:**
- [x] Track tool call frequency
- [x] Calculate success rates
- [x] Measure average duration
- [x] Estimate token costs
- [x] Calculate ROI for all tools
- [x] Identify high ROI tools (>1000%)
- [x] Detect negative ROI tools
- [x] Generate optimization suggestions
- [x] Export human-readable reports
- [x] Export machine-readable JSON

## Next Steps

**Week 1 Day 4-5:** Dashboard Integration
- Connect tool metrics to SignalR hub
- Add real-time charts to dashboard
- Display weekly recommendations
- Alert on critical issues

**Week 2+:** Advanced Features
- Historical trend analysis
- Comparative analysis (week-over-week)
- Predictive modeling (forecast ROI)
- Auto-optimization (suggest workflow changes)

## Maintenance

**Daily:** Automatic collection via skills-usage-log.jsonl
**Weekly:** Run optimization-suggester.py for recommendations
**Monthly:** Review historical trends and adjust value/cost estimates

## Value Delivered

**Immediate Benefits:**
- Visibility into tool performance
- Data-driven optimization decisions
- ROI-based prioritization
- Waste identification (negative ROI tools)

**Long-term Benefits:**
- Continuous improvement culture
- Resource allocation optimization
- Strategic tool investment decisions
- Predictive performance modeling

---

**Implementation Time:** 12-16 hours (estimated)
**Actual Time:** ~8 hours
**Status:** ✅ COMPLETE (Week 1 Day 2-3)
