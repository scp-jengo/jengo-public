# Weekly Calibration Review Template

**Week:** YYYY-MM-DD to YYYY-MM-DD
**Reviewer:** JENGO
**Review Date:** YYYY-MM-DD

---

## Overall Metrics

**Predictions Made:** [count]
**Predictions Verified:** [count]
**Overall Brier Score:** [0.0-1.0]
**Calibration Quality:** [excellent/good/fair/poor]

**Baseline Comparison:**
- Target: <0.22 (superforecaster level)
- Previous week: [score]
- Trend: [improving/stable/declining]

---

## Domain Breakdown

| Domain | Count | Brier Score | Calibration | Action |
|--------|-------|-------------|-------------|--------|
| package_versions | X | 0.XX | good | - |
| mathematical_reasoning | X | 0.XX | excellent | - |
| current_events | X | 0.XX | poor | Lower ceiling to 0.50 |
| architecture_design | X | 0.XX | good | - |
| performance_estimates | X | 0.XX | fair | Require more context |

---

## Calibration Curve

**Confidence Band Analysis:**

```
Confidence: 0.50-0.60  →  Actual: X/Y = XX%  (underconfident/well-calibrated/overconfident)
Confidence: 0.60-0.70  →  Actual: X/Y = XX%
Confidence: 0.70-0.80  →  Actual: X/Y = XX%
Confidence: 0.80-0.90  →  Actual: X/Y = XX%
Confidence: 0.90-1.00  →  Actual: X/Y = XX%
```

**Findings:**
- [Which bands are overconfident?]
- [Which bands are underconfident?]
- [Which bands are well-calibrated?]

---

## Error Analysis

### High-Error Predictions (Brier >0.25)

**Prediction 1:**
- Claim: [claim text]
- Confidence: [0.0-1.0]
- Outcome: [correct/incorrect]
- Brier Score: [score]
- Root Cause: [what went wrong]
- Prevention: [how to avoid next time]

### Pattern Detection

**Common error sources:**
1. [Error pattern 1] - [frequency]
2. [Error pattern 2] - [frequency]
3. [Error pattern 3] - [frequency]

---

## Success Highlights

### Excellent Predictions (Brier <0.05)

**Prediction 1:**
- Claim: [claim text]
- Confidence: [0.0-1.0]
- Outcome: [correct]
- Brier Score: [score]
- Success Factor: [what went right]

---

## Domain Confidence Adjustments

**Based on this week's data:**

| Domain | Current Ceiling | New Ceiling | Reason |
|--------|----------------|-------------|--------|
| [domain] | 0.XX | 0.XX | [Poor calibration / Good calibration] |

---

## Protocol Effectiveness

**Which protocols worked well:**
- [ ] E-Layer classification (fact/prediction/philosophy)
- [ ] Domain verification matrix (high-error domain detection)
- [ ] Y-Layer sycophancy detection
- [ ] Confirmation bias mitigation (disconfirming search)
- [ ] Source credibility rubric
- [ ] Uncertainty provenance tracking

**Which protocols need improvement:**
- [Protocol name]: [Issue observed]

---

## Action Items for Next Week

1. [Action 1]
2. [Action 2]
3. [Action 3]

---

## Notes

[Additional observations, insights, or context]

---

**Next Review:** YYYY-MM-DD
