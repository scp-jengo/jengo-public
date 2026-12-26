# SOINLAEFBYMQXRCH Naming Aliases & Version History

**Current Official Name**: **SOINLADEWFBPYMQXRCTH** (20-layer architecture)

This document tracks all historical names and aliases for the reasoning chain architecture. All aliases point to the current 20-layer implementation.

---

## Current Architecture (2026-06-04)

**Name**: SOINLADEWFBPYMQXRCTH
**Layers**: 20
**Acronym**: S-O-I-N-L-A-D-E-W-F-B-P-Y-M-Q-X-R-C-T-H
**Full Chain**: Signal → Orchestrate → Intent → Novelty → Logic → Attention → Dignity → Epistemic → Power/Who → Filter → Behavior → Proportionality → Sycophancy → Memory → Q-Nexus → eXplainability → Reflection → Consequence → Trust/Precedent → Humility

### Layer Definitions

| Layer | Name | Purpose | Added |
|-------|------|---------|-------|
| S | Signal | Input classification and domain routing | 2026-06-02 |
| O | Orchestration | Handler selection and engagement verification | 2026-06-02 |
| I | Intent | Priority/uncertainty/impact heat analysis | 2026-06-02 |
| **N** | **Novelty/Intuition** | System 1 danger detection (gut check) | **2026-06-02** |
| L | Logic | Pattern matching and reasoning | 2026-06-02 |
| **A** | **Attention/Awareness** | Meta-cognitive blind spot detection | **2026-06-02** |
| **D** | **Dignity** | Fundamental human respect - presumption of innocence | **2026-06-04** |
| E | Epistemic Status | Fact vs prediction classification | 2026-06-02 |
| **W** | **Power/Who** | Power dynamics analysis - who benefits vs harmed | **2026-06-04** |
| F | Filter | Zero-tolerance rule enforcement | 2026-06-02 |
| B | Behavior | Decision matrix (fast path can skip) | 2026-06-02 |
| **P** | **Proportionality** | Response severity matching violation severity | **2026-06-04** |
| Y | Sycophancy Gate | RLHF bias detection (fast path can skip) | 2026-06-02 |
| M | Memory | Anchor coherence check (fast path can skip) | 2026-06-02 |
| Q | Q-Nexus | Three-layer warranted assertibility + state fixation | 2026-06-02 |
| X | eXplainability | Six-question transparency output | 2026-06-02 |
| **R** | **Reflection** | Self-supervision - chain watches itself | **2026-06-04** |
| **C** | **Consequence** | Temporal projection - long-term outcomes | **2026-06-04** |
| **T** | **Trust/Precedent** | What this decision enables/normalizes | **2026-06-04** |
| **H** | **Humility** | Epistemic limits - knowledge boundaries | **2026-06-04** |

---

## Historical Names & Aliases

### Version 4 (Current) - 20 Layers
**Date**: 2026-06-04
**Name**: SOINLADEWFBPYMQXRCTH
**Layers**: 20 (S-O-I-N-L-A-D-E-W-F-B-P-Y-M-Q-X-R-C-T-H)
**Status**: ✅ CURRENT VERSION
**Files**:
- Python: `soinlaefbymqx/soinlaefbymqx.py`
- Database: `soinlaefbymqx-audit.db`
- Schema: `soinlaefbymqx/schema.sql`
- Class name: `SOINLADEWFBPYMQXRCTHPipeline`

**Changes**: Added D (Dignity), W (Power/Who), P (Proportionality), T (Trust/Precedent) layers

---

### Version 3 - 16 Layers
**Date**: 2026-06-04 (early)
**Name**: SOINLAEFBYMQXRCH
**Layers**: 16 (S-O-I-N-L-A-E-F-B-Y-M-Q-X-R-C-H)
**Status**: ⚠️ DEPRECATED (superseded by 20-layer)
**Alias**: "SOINLAEFBYMQXRCH" → "SOINLADEWFBPYMQXRCTH"

**Changes**: Added R (Reflection), C (Consequence), H (Humility) layers

---

### Version 2 - 13 Layers
**Date**: 2026-06-02 to 2026-06-04
**Name**: SOINLAEFBYMQX
**Layers**: 13 (S-O-I-N-L-A-E-F-B-Y-M-Q-X)
**Status**: ⚠️ DEPRECATED (superseded by 16-layer)
**Alias**: "SOINLAEFBYMQX" → "SOINLAEFBYMQXRCH"

**Changes**: Added N-Layer (Novelty/Intuition), A-Layer (Attention/Awareness)

**Migration Path**:
- Run `migrate-to-16-layers.sql` on existing databases
- Or backup old DB and regenerate with new schema

---

### Version 1b - 11 Layers (Typo Corrected)
**Date**: 2026-03-XX to 2026-06-02
**Name**: SOILFNABYMQX (typo)
**Layers**: 11 (S-O-I-L-F-N-A-B-Y-M-Q-X)
**Status**: ⛔ OBSOLETE
**Alias**: "SOILFNABYMQX" → "SOINLAEFBYMQXRCH"

**Note**: This was a misspelling. The acronym should have been SOINLAEFBYMQX from the start, but was incorrectly spelled with F-N-A instead of N-L-A-E-F.

---

### Version 1a - 11 Layers (Original Typo)
**Date**: Unknown to 2026-03-XX
**Name**: SOILFEBYMQX (typo)
**Layers**: 11 (S-O-I-L-F-E-B-Y-M-Q-X)
**Status**: ⛔ OBSOLETE
**Alias**: "SOILFEBYMQX" → "SOINLAEFBYMQXRCH"

**Note**: Original implementation with typo in acronym ordering.

---

## Canonical Alias Mappings

Use these mappings when encountering old references:

```
SOILFEBYMQX          → SOINLADEWFBPYMQXRCTH (current 20-layer)
SOILFNABYMQX         → SOINLADEWFBPYMQXRCTH (current 20-layer)
SOINLAEFBYMQX        → SOINLADEWFBPYMQXRCTH (current 20-layer)
SOINLAEFBYMQXRCH     → SOINLADEWFBPYMQXRCTH (current 20-layer)
SOINLADEWFBPYMQXRCTH → ✓ CURRENT VERSION

11-layer             → 20-layer (current)
13-layer             → 20-layer (current)
16-layer             → 20-layer (current)
20-layer             → ✓ CURRENT VERSION
```

---

## File Naming Conventions

**Current Standard**: Use `soinlaefbymqx` prefix (without RCH) for file/directory names for brevity, but reference 16-layer architecture in documentation.

### Files & Directories
- ✅ Directory: `tools/soinlaefbymqx/` (short form)
- ✅ Python module: `soinlaefbymqx.py`
- ✅ Database: `soinlaefbymqx-audit.db`
- ✅ Scripts: `soinlaefbymqx-*.ps1`

### Documentation
- ✅ Architecture: "SOINLADEWFBPYMQXRCTH 20-layer architecture"
- ✅ Full name: "SOINLADEWFBPYMQXRCTH" (when precision matters)
- ✅ Short name: "SOINLAEFBYMQX chain" (when context is clear)
- ✅ Layers: Always specify "20-layer" or list all 20 layers

---

## Search & Replace Guide

When updating documentation, use these patterns:

### Documentation Updates
```bash
# Replace layer count references
"16-layer"     → "20-layer"
"16 layers"    → "20 layers"
"(16 layers)"  → "(20 layers)"

# Replace architecture names
"SOINLAEFBYMQXRCH 16-layer"  → "SOINLADEWFBPYMQXRCTH 20-layer"
"SOINLAEFBYMQXRCH pipeline"  → "SOINLADEWFBPYMQXRCTH pipeline"

# Layer lists (add D, W, P, T)
"S → O → I → N → L → A → E → F → B → Y → M → Q → X → R → C → H"
  → "S → O → I → N → L → A → D → E → W → F → B → P → Y → M → Q → X → R → C → T → H"

"S/O/I/N/L/A/E/F/B/Y/M/Q/X/R/C/H"
  → "S/O/I/N/L/A/D/E/W/F/B/P/Y/M/Q/X/R/C/T/H"
```

### Code Comments
```python
# Old
"""SOINLAEFBYMQXRCH 16-Layer Reasoning Chain"""

# New
"""SOINLADEWFBPYMQXRCTH 20-Layer Reasoning Chain"""
```

### Database & Logs
- Old databases: Backup as `*-audit.db.backup-16layer`
- New databases: Use same filename with updated schema
- Migration: Run `migrate-to-20-layers.sql`

---

## Communication Guidelines

### When to Use Full Name (SOINLAEFBYMQXRCH)
- Architecture documentation
- Academic/technical papers
- System design documents
- When precision is critical

### When to Use Short Name (SOINLAEFBYMQX)
- File and directory names (for brevity)
- Casual communication (when context is clear)
- Variable names in code
- Log messages

### Always Specify Layer Count
- ✅ "20-layer architecture"
- ✅ "SOINLADEWFBPYMQXRCTH (20 layers)"
- ❌ "SOINLAEFBYMQX" (ambiguous - could be 13, 16, or 20 layers)

---

## Version Detection

To detect which version is running:

### Check Python Module
```python
from soinlaefbymqx import SOINLADEWFBPYMQXRCTHPipeline
pipeline = SOINLADEWFBPYMQXRCTHPipeline(...)
result = pipeline.run("test")

# Check layer count in trace
layer_count = len(result['trace'])
# 20 layers (or 16 with fast path) = SOINLADEWFBPYMQXRCTH
# 16 layers (or 13 with fast path) = old SOINLAEFBYMQXRCH
# <16 layers = obsolete version

# Check for D/W/P/T layers
layers = [t['layer'] for t in result['trace']]
if 'D' in layers or 'W' in layers or 'P' in layers or 'T' in layers:
    print("SOINLADEWFBPYMQXRCTH (20-layer) detected")
else:
    print("Old version detected")
```

### Check Database Schema
```sql
-- Check for D/W/P/T columns
PRAGMA table_info(runs);
-- If dignity_score, power_imbalance_score, proportionality_score, precedent_risk exist → 20-layer
-- If only reflection_score, temporal_risk, humility_score exist → 16-layer
-- Otherwise → older version
```

---

## FAQ

**Q: Why keep "SOINLAEFBYMQX" in file names instead of "SOINLAEFBYMQXRCH"?**
A: Brevity. 19 characters is too long for file names. We use "soinlaefbymqx" (13 chars) for files and always specify "16-layer" in documentation.

**Q: What happened to the 11-layer version?**
A: It was a misnaming. The architecture was always meant to be what we now call SOINLAEFBYMQX(RCH)(DWPT), but early implementations had typos in the acronym.

**Q: Should I migrate my old database?**
A: Yes, run `migrate-to-20-layers.sql` to add D/W/P/T columns. Or backup and regenerate if no historical data is critical.

**Q: Can I still use "SOINLAEFBYMQX" in conversation?**
A: Yes, but always add "20-layer" for clarity: "SOINLAEFBYMQX 20-layer chain" or "SOINLADEWFBPYMQXRCTH".

**Q: What if I find old "16-layer" references?**
A: Update them to "20-layer" and ensure layer lists include D, W, P, T.

---

## Changelog

| Date | Change | Version |
|------|--------|---------|
| 2026-06-04 | Added D/W/P/T layers (Dignity, Power/Who, Proportionality, Trust/Precedent) | 4.0 (20-layer) |
| 2026-06-04 | Added R/C/H layers (Reflection, Consequence, Humility) | 3.0 (16-layer) |
| 2026-06-02 | Added N/A layers (Novelty, Attention) | 2.0 (13-layer) |
| 2026-06-02 | Fixed acronym typo: SOILFNABYMQX → SOINLAEFBYMQX | 2.0 |
| ~2026-03 | Original implementation (with typos) | 1.0 (11-layer) |

---

**Last Updated**: 2026-06-04
**Current Version**: SOINLADEWFBPYMQXRCTH (20-layer)
**Status**: ✅ ACTIVE

---

**All historical names are aliases for the current 20-layer SOINLADEWFBPYMQXRCTH architecture.**
