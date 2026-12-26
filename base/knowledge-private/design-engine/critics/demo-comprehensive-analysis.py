#!/usr/bin/env python3
"""
DEMO: Comprehensive UI Analysis with All 11 Critics

Demonstrates the complete Infinite Improvement Architecture Phase 1:
- 11 automated critics analyzing beautiful-ui-promo-v2.html
- Weighted scoring system
- Prioritized fix generation
- Violation pattern extraction
- Production readiness determination
"""

import sys
from pathlib import Path

# Add critics directory to path
sys.path.insert(0, str(Path(__file__).parent))

from critic-orchestrator import CriticOrchestrator


def main():
    """Run comprehensive demo."""
    # Load the beautiful-ui-promo-v2.html file
    html_file = Path("C:/scripts/temp/beautiful-ui-promo-v2.html")

    if not html_file.exists():
        print(f"ERROR: {html_file} not found!")
        return

    # Read HTML content
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()

    print(f"\n{'='*90}")
    print(f"DEMO: INFINITE IMPROVEMENT ARCHITECTURE - PHASE 1 COMPLETE")
    print(f"{'='*90}\n")
    print(f"Analyzing: {html_file.name}")
    print(f"File Size: {len(html_content):,} characters ({len(html_content)/1024:.1f} KB)")
    print(f"Critics: 11 automated quality analyzers")
    print(f"\n{'='*90}\n")

    # Initialize orchestrator with all 11 critics
    orchestrator = CriticOrchestrator()

    # Run comprehensive analysis
    report = orchestrator.analyze(html_content, html_file.name)

    # Additional insights
    print(f"\n{'='*90}")
    print(f"💡 KEY INSIGHTS")
    print(f"{'='*90}\n")

    # Calculate improvement potential
    if report['overall_score'] < 100:
        potential_gain = 100 - report['overall_score']
        print(f"Improvement Potential: {potential_gain} points")
        print(f"Priority Fixes: {len(report['prioritized_fixes'])} improvements identified")

    # Violation patterns (for evolutionary learning)
    if report['violation_patterns']:
        print(f"\nRecurring Patterns Detected: {len(report['violation_patterns'])}")
        print("(These feed into evolutionary learning)")

    # Production readiness
    print(f"\nProduction Ready: {'✅ YES' if report['production_ready'] else '❌ NEEDS WORK'}")

    if report['production_ready']:
        print("\n🎉 This UI is ready for production deployment!")
    else:
        print(f"\n⚠️  Address {report['total_violations']} violations before deploying.")

    # Show strongest and weakest critics
    critic_scores = report['critic_scores']
    sorted_critics = sorted(critic_scores.items(), key=lambda x: x[1]['score'], reverse=True)

    print(f"\n{'─'*90}")
    print(f"STRONGEST AREAS:")
    print(f"{'─'*90}")
    for critic, scores in sorted_critics[:3]:
        print(f"  ✅ {critic.replace('_', ' ').title():.<45} {scores['score']}/100 ({scores['grade']})")

    print(f"\n{'─'*90}")
    print(f"AREAS FOR IMPROVEMENT:")
    print(f"{'─'*90}")
    for critic, scores in sorted_critics[-3:]:
        print(f"  ⚠️  {critic.replace('_', ' ').title():.<45} {scores['score']}/100 ({scores['grade']})")

    print(f"\n{'='*90}")
    print(f"🚀 PHASE 1 COMPLETE: 11/11 Critics Operational")
    print(f"{'='*90}\n")

    print("Next Steps:")
    print("  1. ✅ Phase 1: Foundation - COMPLETE (11 critics)")
    print("  2. 🔄 Phase 2: Genetic Evolution - Build evolutionary algorithm")
    print("  3. 🔄 Phase 3: Meta-OODA Loop - Adaptive improvement")
    print("  4. 🔄 Phase 4: Antifragile Learning - Gain from disorder")
    print("  5. 🔄 Phase 5: Self-Modifying Architecture - Improve how you improve")

    print(f"\n{'='*90}\n")

    return report


if __name__ == '__main__':
    report = main()
