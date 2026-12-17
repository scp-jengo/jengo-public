# Tool Metrics System

**Status:** Prototype scripts
**Created:** 2026-04-05

## Overview

The Tool Metrics System tracks performance, calculates ROI, and generates optimization recommendations for all Jengo tools and skills. This system enables continuous improvement through data-driven insights.

## Architecture

```
<knowledge-repo>/
└── metrics/
    ├── tool-performance-tracker.py        # Usage statistics
    ├── roi-calculator.py                  # Value calculation
    ├── optimization-suggester.py          # Improvement recommendations
    └── reports/
        ├── tool-metrics-YYYYMMDD-HHMMSS.json
        ├── roi-report-YYYYMMDD-HHMMSS.json
        ├── optimization-recommendations-YYYYMMDD-HHMMSS.json
        └── tool-usage-report.md            # Human-readable report
```

## Components

### 1. Tool Performance Tracker

**File:** `tool-performance-tracker.py`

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

**File:** `roi-calculator.py`

Calculates return on investment for each tool:

**Formula:** ROI = (Value - Cost) / Cost × 100%

Where:
- **Value** = hours_saved_per_call × successful_calls
- **Cost** = hours_spent_per_call × total_calls

**Value Estimates (illustrative defaults; replace with your own measurements):**
- Deployment tools: 0.5 hours (30 min saved)
- Implementation tools: 2.0 hours (automates coding)
- Intelligence tools: 3.0 hours (replaces research)
- Utility tools: 0.02-0.25 hours (5-15 min saved)

**Cost Estimates (illustrative defaults):**
- Expensive tools: 0.5 hours LLM time (long analysis skills)
- Medium tools: 0.17 hours (reviews, deployments)
- Low-cost tools: 0.01-0.02 hours (status checks)

**Usage:**
```bash
python roi-calculator.py
```

**Output:** `reports/roi-report-YYYYMMDD-HHMMSS.json`

### 3. Optimization Suggester

**File:** `optimization-suggester.py`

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
cd <knowledge-repo>/metrics

# 1. Generate performance metrics
python tool-performance-tracker.py

# 2. Calculate ROI
python roi-calculator.py

# 3. Generate recommendations
python optimization-suggester.py

# 4. View report
cat tool-usage-report.md
```

## Maintenance

**Daily:** Collect usage into skills-usage-log.jsonl (you provide the logging)
**Weekly:** Run optimization-suggester.py for recommendations
**Monthly:** Review historical trends and adjust value/cost estimates

