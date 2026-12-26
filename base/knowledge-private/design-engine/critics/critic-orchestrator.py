#!/usr/bin/env python3
"""
Critic Orchestrator - Multi-Critic Analysis Engine

Part of the Infinite Improvement Architecture (Phase 1: Foundation)
Runs all automated critics and generates comprehensive quality report.

Integrates:
- Accessibility Critic (WCAG 2.1 AA compliance)
- Visual Hierarchy Critic (Design structure)
- Performance Critic (Web performance)
- Image Usage Critic (Visual richness)
- [Future: 7 more critics]

Generates:
- Overall quality score (0-100)
- Per-critic breakdown
- Prioritized fix list
- Violation patterns (for evolution)
"""

import sys
from pathlib import Path
from typing import Dict, List
from datetime import datetime
import json

# Import all critics
sys.path.append(str(Path(__file__).parent))
from accessibility_critic import AccessibilityCritic
from visual_hierarchy_critic import VisualHierarchyCritic
from performance_critic import PerformanceCritic
from image_usage_critic import ImageUsageCritic
from semantic_html_critic import SemanticHTMLCritic
from responsiveness_critic import ResponsivenessCritic
from animation_critic import AnimationCritic
from brand_consistency_critic import BrandConsistencyCritic
from ux_flow_critic import UXFlowCritic
from code_quality_critic import CodeQualityCritic
from aesthetic_critic import AestheticCritic


class CriticOrchestrator:
    """Orchestrates multiple critics for comprehensive analysis."""

    def __init__(self, log_dir: str = "C:/scripts/design-engine/critics/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        # Initialize all 11 critics
        self.critics = {
            'accessibility': AccessibilityCritic(log_dir),
            'visual_hierarchy': VisualHierarchyCritic(log_dir),
            'performance': PerformanceCritic(log_dir),
            'image_usage': ImageUsageCritic(log_dir),
            'semantic_html': SemanticHTMLCritic(log_dir),
            'responsiveness': ResponsivenessCritic(log_dir),
            'animation': AnimationCritic(log_dir),
            'brand_consistency': BrandConsistencyCritic(log_dir),
            'ux_flow': UXFlowCritic(log_dir),
            'code_quality': CodeQualityCritic(log_dir),
            'aesthetic': AestheticCritic(log_dir)
        }

    def analyze(self, html_content: str, file_name: str = "generated-ui") -> Dict:
        """
        Run all critics and generate comprehensive report.

        Returns:
            {
                'overall_score': 0-100,
                'overall_grade': 'A+' to 'F',
                'critic_scores': {...},
                'total_violations': int,
                'total_warnings': int,
                'prioritized_fixes': [...],
                'violation_patterns': [...],
                'production_ready': bool
            }
        """
        print(f"\n{'='*80}")
        print(f"🔬 CRITIC ORCHESTRATOR - Comprehensive UI Analysis")
        print(f"{'='*80}\n")
        print(f"Analyzing: {file_name}")
        print(f"Timestamp: {datetime.now().isoformat()}")
        print(f"\n{'─'*80}\n")

        # Run all critics
        results = {}
        for critic_name, critic in self.critics.items():
            print(f"Running {critic_name.replace('_', ' ').title()} Critic...", end=' ')
            try:
                result = critic.analyze(html_content, file_name)
                results[critic_name] = result
                print(f"✓ Score: {result['score']}/100 (Grade: {result['grade']})")
            except Exception as e:
                print(f"✗ Error: {e}")
                results[critic_name] = {
                    'score': 0,
                    'grade': 'F',
                    'error': str(e),
                    'violations': [],
                    'warnings': [],
                    'passes': [],
                    'fixes': []
                }

        print(f"\n{'─'*80}\n")

        # Calculate overall scores
        overall_analysis = self._calculate_overall_scores(results)

        # Generate prioritized fix list
        prioritized_fixes = self._prioritize_fixes(results)

        # Extract violation patterns (for evolutionary learning)
        violation_patterns = self._extract_patterns(results)

        # Determine if production ready
        production_ready = self._is_production_ready(overall_analysis)

        # Compile final report
        report = {
            'file_name': file_name,
            'timestamp': datetime.now().isoformat(),
            'overall_score': overall_analysis['overall_score'],
            'overall_grade': overall_analysis['overall_grade'],
            'critic_scores': overall_analysis['critic_scores'],
            'total_violations': overall_analysis['total_violations'],
            'total_warnings': overall_analysis['total_warnings'],
            'total_passes': overall_analysis['total_passes'],
            'prioritized_fixes': prioritized_fixes,
            'violation_patterns': violation_patterns,
            'production_ready': production_ready,
            'individual_results': results
        }

        # Display report
        self._display_report(report)

        # Log report
        self._log_report(report)

        return report

    def _calculate_overall_scores(self, results: Dict) -> Dict:
        """Calculate aggregated scores across all critics."""
        critic_scores = {}
        total_violations = 0
        total_warnings = 0
        total_passes = 0

        # Weighted scoring (some critics more critical than others)
        weights = {
            'accessibility': 1.5,       # WCAG compliance is critical
            'image_usage': 1.3,         # Images are mandatory (user feedback)
            'performance': 1.2,         # Critical for UX
            'semantic_html': 1.1,       # SEO and accessibility
            'responsiveness': 1.2,      # Must work on all devices
            'visual_hierarchy': 1.0,    # Important for clarity
            'animation': 0.9,           # Polish, not critical
            'brand_consistency': 0.9,   # Polish, not critical
            'ux_flow': 1.1,             # Conversion critical
            'code_quality': 0.8,        # Maintainability, less critical
            'aesthetic': 0.8            # Delight, less critical
        }

        weighted_sum = 0
        weight_total = 0

        for critic_name, result in results.items():
            score = result.get('score', 0)
            grade = result.get('grade', 'F')
            critic_scores[critic_name] = {'score': score, 'grade': grade}

            weight = weights.get(critic_name, 1.0)
            weighted_sum += score * weight
            weight_total += weight

            # Count violations/warnings
            total_violations += len(result.get('violations', []))
            total_warnings += len(result.get('warnings', []))
            total_passes += len(result.get('passes', []))

        # Calculate weighted overall score
        overall_score = int(weighted_sum / weight_total) if weight_total > 0 else 0
        overall_grade = self._calculate_grade(overall_score)

        return {
            'overall_score': overall_score,
            'overall_grade': overall_grade,
            'critic_scores': critic_scores,
            'total_violations': total_violations,
            'total_warnings': total_warnings,
            'total_passes': total_passes
        }

    def _prioritize_fixes(self, results: Dict) -> List[Dict]:
        """Prioritize all fixes across critics by impact and effort."""
        all_fixes = []

        # Collect all fixes
        for critic_name, result in results.items():
            fixes = result.get('fixes', [])
            for fix in fixes:
                fix['critic'] = critic_name
                all_fixes.append(fix)

        # Priority ordering
        priority_order = {
            'critical': 0,
            'high': 1,
            'medium': 2,
            'low': 3
        }

        # Sort by priority
        all_fixes.sort(key=lambda f: priority_order.get(f.get('priority', 'low'), 99))

        return all_fixes

    def _extract_patterns(self, results: Dict) -> List[Dict]:
        """Extract violation patterns for evolutionary learning."""
        patterns = []

        # Count violations by rule across critics
        rule_counts = {}

        for critic_name, result in results.items():
            violations = result.get('violations', [])
            for violation in violations:
                rule = violation.get('rule', 'unknown')
                if rule not in rule_counts:
                    rule_counts[rule] = {
                        'count': 0,
                        'critics': [],
                        'severity': violation.get('severity', 'medium')
                    }
                rule_counts[rule]['count'] += 1
                if critic_name not in rule_counts[rule]['critics']:
                    rule_counts[rule]['critics'].append(critic_name)

        # Convert to pattern list
        for rule, data in rule_counts.items():
            if data['count'] >= 2:  # Pattern emerges if violation appears 2+ times
                patterns.append({
                    'rule': rule,
                    'frequency': data['count'],
                    'affected_critics': data['critics'],
                    'severity': data['severity'],
                    'pattern_type': 'recurring_violation'
                })

        return patterns

    def _is_production_ready(self, overall_analysis: Dict) -> bool:
        """Determine if UI is production ready."""
        score = overall_analysis['overall_score']
        violations = overall_analysis['total_violations']

        # Production ready criteria:
        # - Overall score >= 80
        # - Zero critical violations
        # - Max 3 high-severity violations

        if score >= 80 and violations <= 3:
            return True
        return False

    def _calculate_grade(self, score: int) -> str:
        """Convert score to letter grade."""
        if score >= 97: return 'A+'
        if score >= 93: return 'A'
        if score >= 90: return 'A-'
        if score >= 87: return 'B+'
        if score >= 83: return 'B'
        if score >= 80: return 'B-'
        if score >= 77: return 'C+'
        if score >= 73: return 'C'
        if score >= 70: return 'C-'
        if score >= 67: return 'D+'
        if score >= 63: return 'D'
        if score >= 60: return 'D-'
        return 'F'

    def _display_report(self, report: Dict):
        """Display comprehensive report in console."""
        print(f"{'='*80}")
        print(f"📊 COMPREHENSIVE ANALYSIS REPORT")
        print(f"{'='*80}\n")

        # Overall scores
        print(f"Overall Score: {report['overall_score']}/100 (Grade: {report['overall_grade']})")
        print(f"Production Ready: {'✓ YES' if report['production_ready'] else '✗ NO'}\n")

        # Per-critic breakdown
        print(f"{'─'*80}")
        print(f"CRITIC SCORES:")
        print(f"{'─'*80}")
        for critic_name, scores in report['critic_scores'].items():
            print(f"  {critic_name.replace('_', ' ').title():.<40} {scores['score']:>3}/100 ({scores['grade']})")

        print(f"\n{'─'*80}")
        print(f"SUMMARY:")
        print(f"{'─'*80}")
        print(f"  Total Violations: {report['total_violations']}")
        print(f"  Total Warnings:   {report['total_warnings']}")
        print(f"  Total Passes:     {report['total_passes']}")

        # Prioritized fixes
        if report['prioritized_fixes']:
            print(f"\n{'─'*80}")
            print(f"PRIORITIZED FIXES (Top 10):")
            print(f"{'─'*80}")
            for i, fix in enumerate(report['prioritized_fixes'][:10], 1):
                print(f"\n  {i}. [{fix['priority'].upper()}] {fix['fix']}")
                print(f"     Critic: {fix['critic'].replace('_', ' ').title()}")
                print(f"     Example: {fix['example']}")
                if fix.get('count'):
                    print(f"     Affects: {fix['count']} elements")

        # Violation patterns
        if report['violation_patterns']:
            print(f"\n{'─'*80}")
            print(f"RECURRING VIOLATION PATTERNS:")
            print(f"{'─'*80}")
            for pattern in report['violation_patterns']:
                print(f"  • {pattern['rule']} (frequency: {pattern['frequency']}, severity: {pattern['severity']})")
                print(f"    Affected critics: {', '.join(pattern['affected_critics'])}")

        print(f"\n{'='*80}\n")

    def _log_report(self, report: Dict):
        """Log comprehensive report to file."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = self.log_dir / f"comprehensive_report_{timestamp}.json"

        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)

        print(f"[Critic Orchestrator] Full report saved to: {log_file}\n")


def main():
    """Example usage."""
    orchestrator = CriticOrchestrator()

    # Example HTML (from beautiful-ui-promo-v2.html)
    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Beautiful UI Generator</title>
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <style>
            body { margin: 0; font-family: sans-serif; }
            .hero {
                min-height: 100vh;
                background-image: url('https://images.unsplash.com/photo-1639322537228-f710d846310a');
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
                position: relative;
            }
            .hero::before {
                content: '';
                position: absolute;
                inset: 0;
                background: linear-gradient(135deg,
                    rgba(99, 102, 241, 0.88) 0%,
                    rgba(168, 85, 247, 0.78) 100%
                );
                backdrop-filter: blur(2px);
            }
            .glass-card {
                background: rgba(255, 255, 255, 0.15);
                backdrop-filter: blur(20px) saturate(180%);
                border: 1px solid rgba(255, 255, 255, 0.3);
            }
        </style>
    </head>
    <body>
        <header>
            <nav aria-label="Main navigation">
                <a href="#main">Skip to main content</a>
                <a href="/">Home</a>
            </nav>
        </header>
        <main id="main">
            <section class="hero">
                <h1 class="text-6xl font-bold">Beautiful UI Generator</h1>
                <p class="text-xl">Generate stunning UIs in seconds</p>
                <button aria-label="Get started">Get Started</button>
            </section>
            <section class="py-24">
                <h2 class="text-4xl font-bold">Features</h2>
                <div class="glass-card">
                    <h3 class="text-2xl">Fast Generation</h3>
                    <p>84x faster than manual</p>
                </div>
            </section>
        </main>
        <footer>
            <p>&copy; 2026 Beautiful UI</p>
        </footer>
        <script src="app.js" defer></script>
    </body>
    </html>
    """

    # Run comprehensive analysis
    report = orchestrator.analyze(html, "example-ui.html")

    # Access report data
    if report['production_ready']:
        print("✅ UI is production ready!")
    else:
        print(f"⚠️ UI needs work. Score: {report['overall_score']}/100")


if __name__ == '__main__':
    main()
