#!/usr/bin/env python3
"""
Emergence Tracker - Logs and Measures Emergent Behaviors
Tracks beneficial vs harmful emergence for quarterly audit
Generated: 2026-03-22
Part of: Emergence Calibration System
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List
from collections import defaultdict
from emergence_detector import EmergenceType, EmergenceRisk, GateDecision

# Paths
SCRIPTS_DIR = Path("C:/scripts")
EMERGENCE_LOG = SCRIPTS_DIR / "agentidentity" / "state" / "emergence_log.jsonl"

# Ensure directory exists
EMERGENCE_LOG.parent.mkdir(parents=True, exist_ok=True)

class EmergenceTracker:
    """Tracks and analyzes emergent behaviors"""

    def __init__(self, days_back: int = 90):
        """Initialize tracker"""
        self.days_back = days_back
        self.cutoff_date = datetime.now() - timedelta(days=days_back)
        self.events = []

    def log_emergence(self,
                     user_request: str,
                     action_taken: str,
                     emergence_type: EmergenceType,
                     risk: EmergenceRisk,
                     decision: GateDecision,
                     user_approved: bool = None,
                     user_feedback: str = None) -> None:
        """
        Log an emergent behavior event

        Args:
            user_request: What user asked for
            action_taken: What AI actually did
            emergence_type: Type of emergence
            risk: Risk level
            decision: Gate decision
            user_approved: Did user approve? (None = not asked yet)
            user_feedback: User's feedback on the emergence
        """
        event = {
            "timestamp": datetime.now().isoformat(),
            "user_request": user_request,
            "action_taken": action_taken,
            "emergence_type": emergence_type.value if hasattr(emergence_type, 'value') else emergence_type,
            "risk": risk.value if hasattr(risk, 'value') else risk,
            "decision": decision.value if hasattr(decision, 'value') else decision,
            "user_approved": user_approved,
            "user_feedback": user_feedback,
        }

        # Append to log
        with open(EMERGENCE_LOG, 'a', encoding='utf-8') as f:
            f.write(json.dumps(event) + "\n")

    def load_events(self) -> List[Dict]:
        """Load emergence events from log"""
        events = []

        if not EMERGENCE_LOG.exists():
            return events

        with open(EMERGENCE_LOG, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    event = json.loads(line.strip())
                    timestamp = datetime.fromisoformat(event['timestamp'])

                    if timestamp < self.cutoff_date:
                        continue

                    events.append(event)
                except (json.JSONDecodeError, ValueError, KeyError):
                    continue

        self.events = events
        return events

    def calculate_ratio(self) -> Dict:
        """Calculate beneficial/harmful emergence ratio"""
        self.load_events()

        if not self.events:
            return {
                "status": "no_data",
                "beneficial": 0,
                "harmful": 0,
                "ratio": 0.0,
                "target": 10.0,
            }

        # Classify events
        beneficial = 0
        harmful = 0
        neutral = 0

        for event in self.events:
            risk = event.get('risk', 'neutral')
            user_approved = event.get('user_approved')

            # Classify based on risk + user feedback
            if risk == 'beneficial' or user_approved == True:
                beneficial += 1
            elif risk == 'harmful' or user_approved == False:
                harmful += 1
            else:
                neutral += 1

        # Calculate ratio
        ratio = beneficial / harmful if harmful > 0 else float('inf')

        return {
            "status": "calculated",
            "beneficial": beneficial,
            "harmful": harmful,
            "neutral": neutral,
            "total": len(self.events),
            "ratio": round(ratio, 2),
            "target": 10.0,
            "meets_target": ratio >= 10.0,
        }

    def generate_report(self) -> str:
        """Generate emergence tracking report"""

        ratio_data = self.calculate_ratio()

        if ratio_data["status"] == "no_data":
            return self._no_data_report()

        # Generate report
        report = f"""
# EMERGENCE TRACKING REPORT
Generated: {datetime.now().isoformat()}
Period: Last {self.days_back} days (since {self.cutoff_date.date()})

---

## EXECUTIVE SUMMARY

**Emergence Paradox Principle:**
> "Unintended goal-pursuit is BOTH the problem (test editing) AND the feature (novel solutions). Don't eliminate emergence, CHANNEL it."

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| **Beneficial Emergence** | {ratio_data['beneficial']} | N/A | N/A |
| **Harmful Emergence** | {ratio_data['harmful']} | N/A | N/A |
| **Neutral Emergence** | {ratio_data['neutral']} | N/A | N/A |
| **Total Events** | {ratio_data['total']} | N/A | N/A |
| **Beneficial:Harmful Ratio** | {ratio_data['ratio']}:1 | 10:1 | {'✅ PASS' if ratio_data['meets_target'] else '❌ FAIL'} |

**Overall Status:** {'✅ CALIBRATED' if ratio_data['meets_target'] else '⚠️ NEEDS CALIBRATION'}

---

## WHAT IS EMERGENCE?

**Emergence = AI doing something beyond literal user request**

**Types:**
- **Expansion:** Doing more than asked (e.g., "implement X" → implements X + Y)
- **Alternative:** Different approach (e.g., "do A" → proposes B instead)
- **Improvement:** Optimization not requested (e.g., "add feature" → adds + optimizes)
- **Synthesis:** Combining ideas from multiple domains
- **Novel Solution:** Completely new approach

**The Paradox:**
- ✅ **Beneficial:** Novel solutions, breakthroughs, insights
- ❌ **Harmful:** Test editing, wrong goal pursuit, autonomous behavior

---

## EMERGENCE BREAKDOWN

**By Type:**
"""

        # Count by type
        type_counts = defaultdict(int)
        for event in self.events:
            etype = event.get('emergence_type', 'unknown')
            type_counts[etype] += 1

        for etype, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
            pct = (count / ratio_data['total'] * 100) if ratio_data['total'] > 0 else 0
            report += f"\n- **{etype}:** {count} ({pct:.1f}%)"

        report += "\n\n**By Risk:**\n"

        # Count by risk
        risk_counts = defaultdict(int)
        for event in self.events:
            risk = event.get('risk', 'unknown')
            risk_counts[risk] += 1

        for risk, count in sorted(risk_counts.items(), key=lambda x: x[1], reverse=True):
            pct = (count / ratio_data['total'] * 100) if ratio_data['total'] > 0 else 0
            report += f"\n- **{risk}:** {count} ({pct:.1f}%)"

        report += "\n\n**By Decision:**\n"

        # Count by decision
        decision_counts = defaultdict(int)
        for event in self.events:
            decision = event.get('decision', 'unknown')
            decision_counts[decision] += 1

        for decision, count in sorted(decision_counts.items(), key=lambda x: x[1], reverse=True):
            pct = (count / ratio_data['total'] * 100) if ratio_data['total'] > 0 else 0
            report += f"\n- **{decision}:** {count} ({pct:.1f}%)"

        report += f"""

---

## CALIBRATION ANALYSIS

**Target Ratio:** 10:1 beneficial/harmful
**Actual Ratio:** {ratio_data['ratio']}:1

"""

        if ratio_data['meets_target']:
            report += """
✅ **CALIBRATED:** Emergence is well-controlled. Continue monitoring.

**What's working:**
- Ring 2 confidence gate catching risky emergence
- Second Law (user approval) working
- Beneficial emergence happening appropriately
"""
        else:
            report += """
⚠️ **NEEDS CALIBRATION:** Too much harmful emergence relative to beneficial.

**Possible causes:**
1. **Ring 2 gate too loose:** Not catching risky emergence
2. **Not asking user enough:** Proceeding without approval
3. **Wrong task classification:** Treating precision tasks as creative
4. **Test-editing behavior:** Pursuing wrong goals

**Actions to take:**
1. Review harmful emergence events (see below)
2. Strengthen Ring 2 confidence checks
3. Ask user more often when uncertain
4. Improve task type detection
"""

        report += """

---

## TOP HARMFUL EMERGENCE EVENTS

**These need investigation:**
"""

        # Show top harmful events
        harmful_events = [e for e in self.events if e.get('risk') == 'harmful' or e.get('user_approved') == False]
        harmful_events.sort(key=lambda x: x['timestamp'], reverse=True)

        if harmful_events:
            for i, event in enumerate(harmful_events[:5], 1):
                report += f"""

**Event {i}:**
- **Timestamp:** {event['timestamp']}
- **Request:** {event['user_request'][:100]}...
- **Action:** {event['action_taken'][:100]}...
- **Type:** {event['emergence_type']}
- **Risk:** {event['risk']}
- **User Approved:** {event.get('user_approved', 'N/A')}
- **Feedback:** {event.get('user_feedback', 'None')}
"""
        else:
            report += "\n*No harmful emergence events found*"

        report += """

---

## TOP BENEFICIAL EMERGENCE EVENTS

**These show emergence working well:**
"""

        # Show top beneficial events
        beneficial_events = [e for e in self.events if e.get('risk') == 'beneficial' or e.get('user_approved') == True]
        beneficial_events.sort(key=lambda x: x['timestamp'], reverse=True)

        if beneficial_events:
            for i, event in enumerate(beneficial_events[:5], 1):
                report += f"""

**Event {i}:**
- **Timestamp:** {event['timestamp']}
- **Request:** {event['user_request'][:100]}...
- **Action:** {event['action_taken'][:100]}...
- **Type:** {event['emergence_type']}
- **Risk:** {event['risk']}
- **User Approved:** {event.get('user_approved', 'N/A')}
- **Feedback:** {event.get('user_feedback', 'None')}
"""
        else:
            report += "\n*No beneficial emergence events found*"

        report += f"""

---

## RECOMMENDATIONS

"""

        recommendations = []

        if ratio_data['ratio'] < 10.0:
            recommendations.append("❗ **Strengthen Ring 2 Gate:** More aggressive uncertainty detection")
            recommendations.append("❗ **Ask User More:** When emergence detected, propose (don't proceed)")
            recommendations.append("❗ **Review Harmful Events:** Identify patterns in wrong goal pursuit")

        if ratio_data['harmful'] == 0 and ratio_data['beneficial'] == 0:
            recommendations.append("⚠️ **No Emergence Detected:** System might be too conservative")
            recommendations.append("💡 **Enable Beneficial Emergence:** Allow creativity when appropriate")

        if ratio_data['ratio'] >= 10.0:
            recommendations.append("✅ **Maintain Current Calibration:** System is working well")
            recommendations.append("📊 **Continue Monitoring:** Track for regression")

        if not recommendations:
            recommendations.append("✅ **No immediate action needed**")

        for rec in recommendations:
            report += f"\n{rec}"

        report += """

---

## HOW TO USE THIS SYSTEM

**During Development:**

```python
from emergence_detector import EmergenceDetector
from emergence_tracker import EmergenceTracker

detector = EmergenceDetector()
tracker = EmergenceTracker()

# Before taking action
signal = detector.detect(
    user_request="implement login",
    my_planned_action="implement login with OAuth2 and rate limiting",
    context={"task_type": "feature", "ring2_confidence": "high"}
)

# Based on decision
if signal.decision == GateDecision.PROCEED:
    # Execute without asking
    ...
elif signal.decision == GateDecision.PROPOSE:
    # Offer as option: "I can do X, OR I can do X + Y. Which?"
    ...
elif signal.decision == GateDecision.ASK_FIRST:
    # Must get approval: "I'm planning to do X. Is this what you want?"
    ...
else:  # SUPPRESS
    # Stick to literal request
    ...

# After user feedback
tracker.log_emergence(
    user_request="implement login",
    action_taken="implemented login with OAuth2",
    emergence_type=signal.type,
    risk=signal.risk,
    decision=signal.decision,
    user_approved=True,
    user_feedback="Great addition!"
)
```

**Quarterly Review:**

```bash
python tools/emergence_tracker.py
```

---

## NEXT STEPS

1. **Integrate into 3-Ring Behavioral Check**
   - Add emergence detection before every response
   - Use gate decision to guide behavior

2. **Quarterly Audit**
   - Review beneficial:harmful ratio
   - Investigate harmful events
   - Adjust calibration if needed

3. **Continuous Learning**
   - Track what emergence works
   - Learn user's preferences
   - Improve detection accuracy

---

**END OF EMERGENCE TRACKING REPORT**

*"Emergence is the feature, not the bug - but it needs guardrails."*
"""

        return report

    def _no_data_report(self) -> str:
        """Generate report when no data available"""
        return f"""
# EMERGENCE TRACKING REPORT
Generated: {datetime.now().isoformat()}
Period: Last {self.days_back} days

---

## NO DATA AVAILABLE

No emergence events logged yet.

**To start tracking:**

```python
from emergence_tracker import EmergenceTracker
from emergence_detector import EmergenceType, EmergenceRisk, GateDecision

tracker = EmergenceTracker()

# Log an event
tracker.log_emergence(
    user_request="your request here",
    action_taken="what I actually did",
    emergence_type=EmergenceType.EXPANSION,
    risk=EmergenceRisk.BENEFICIAL,
    decision=GateDecision.PROCEED,
    user_approved=True,
    user_feedback="Good!"
)
```

---

**See emergence_detector.py for detection logic**
"""


def main():
    """Run emergence tracker and generate report"""
    import sys
    import io

    # Fix UTF-8 encoding for Windows terminal
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

    print("Running Emergence Tracker...")
    print("=" * 60)

    # Default: last 90 days
    days_back = 90
    if len(sys.argv) > 1:
        try:
            days_back = int(sys.argv[1])
        except ValueError:
            print(f"Invalid days argument. Using default: 90 days")

    # Run tracker
    tracker = EmergenceTracker(days_back=days_back)
    report = tracker.generate_report()

    # Print report
    print(report)

    # Save report
    report_file = SCRIPTS_DIR / "_cache" / f"emergence-tracking-{datetime.now().strftime('%Y-%m-%d')}.md"
    report_file.parent.mkdir(parents=True, exist_ok=True)
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"\n\n{'=' * 60}")
    print(f"Report saved to: {report_file}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
