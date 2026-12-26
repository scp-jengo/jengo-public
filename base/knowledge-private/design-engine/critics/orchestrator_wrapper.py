#!/usr/bin/env python3
"""
Orchestrator Wrapper - Handles hyphenated filenames

The original orchestrator expects underscore imports,
but files use hyphens. This wrapper fixes that.
"""

import sys
import importlib.util
from pathlib import Path
from typing import Dict, List
from datetime import datetime
import json


def load_critic(name: str, critics_dir: Path):
    """Load a critic module from hyphenated filename."""
    file_path = critics_dir / f"{name.replace('_', '-')}.py"
    spec = importlib.util.spec_from_file_location(name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CriticOrchestrator:
    """Orchestrates multiple critics for comprehensive analysis."""

    def __init__(self, log_dir: str = "C:/scripts/design-engine/critics/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        critics_dir = Path(__file__).parent

        # Load all 11 critic modules
        print("Loading critics...", end=' ')

        accessibility = load_critic("accessibility_critic", critics_dir)
        visual_hierarchy = load_critic("visual_hierarchy_critic", critics_dir)
        performance = load_critic("performance_critic", critics_dir)
        image_usage = load_critic("image_usage_critic", critics_dir)
        semantic_html = load_critic("semantic_html_critic", critics_dir)
        responsiveness = load_critic("responsiveness_critic", critics_dir)
        animation = load_critic("animation_critic", critics_dir)
        brand_consistency = load_critic("brand_consistency_critic", critics_dir)
        ux_flow = load_critic("ux_flow_critic", critics_dir)
        code_quality = load_critic("code_quality_critic", critics_dir)
        aesthetic = load_critic("aesthetic_critic", critics_dir)

        # Initialize all 11 critics
        self.critics = {
            'accessibility': accessibility.AccessibilityCritic(str(log_dir)),
            'visual_hierarchy': visual_hierarchy.VisualHierarchyCritic(str(log_dir)),
            'performance': performance.PerformanceCritic(str(log_dir)),
            'image_usage': image_usage.ImageUsageCritic(str(log_dir)),
            'semantic_html': semantic_html.SemanticHTMLCritic(str(log_dir)),
            'responsiveness': responsiveness.ResponsivenessCritic(str(log_dir)),
            'animation': animation.AnimationCritic(str(log_dir)),
            'brand_consistency': brand_consistency.BrandConsistencyCritic(str(log_dir)),
            'ux_flow': ux_flow.UXFlowCritic(str(log_dir)),
            'code_quality': code_quality.CodeQualityCritic(str(log_dir)),
            'aesthetic': aesthetic.AestheticCritic(str(log_dir))
        }

        print("✓")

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
                    'violations': [],
                    'warnings': []
                }

        print(f"\n{'─'*80}\n")

        # Calculate weighted overall score
        weights = {
            'accessibility': 1.5,
            'image_usage': 1.3,
            'performance': 1.2,
            'semantic_html': 1.1,
            'responsiveness': 1.2,
            'visual_hierarchy': 1.0,
            'animation': 0.9,
            'brand_consistency': 0.9,
            'ux_flow': 1.1,
            'code_quality': 0.8,
            'aesthetic': 0.8
        }

        weighted_sum = 0
        weight_sum = 0
        for critic_name, result in results.items():
            weight = weights.get(critic_name, 1.0)
            weighted_sum += result['score'] * weight
            weight_sum += weight

        overall_score = round(weighted_sum / weight_sum) if weight_sum > 0 else 0

        # Calculate grade
        if overall_score >= 97:
            overall_grade = 'A+'
        elif overall_score >= 93:
            overall_grade = 'A'
        elif overall_score >= 90:
            overall_grade = 'A-'
        elif overall_score >= 87:
            overall_grade = 'B+'
        elif overall_score >= 83:
            overall_grade = 'B'
        elif overall_score >= 80:
            overall_grade = 'B-'
        elif overall_score >= 77:
            overall_grade = 'C+'
        elif overall_score >= 73:
            overall_grade = 'C'
        elif overall_score >= 70:
            overall_grade = 'C-'
        elif overall_score >= 67:
            overall_grade = 'D+'
        elif overall_score >= 63:
            overall_grade = 'D'
        elif overall_score >= 60:
            overall_grade = 'D-'
        else:
            overall_grade = 'F'

        # Collect all violations and warnings
        all_violations = []
        all_warnings = []
        for critic_name, result in results.items():
            for violation in result.get('violations', []):
                all_violations.append({
                    'critic': critic_name,
                    'severity': 'error',
                    'issue': violation
                })
            for warning in result.get('warnings', []):
                all_warnings.append({
                    'critic': critic_name,
                    'severity': 'warning',
                    'issue': warning
                })

        # Prioritize fixes (errors first, then by critic weight)
        prioritized_fixes = sorted(
            all_violations + all_warnings,
            key=lambda x: (0 if x['severity'] == 'error' else 1, -weights.get(x['critic'], 1.0))
        )

        # Production ready if score >= 80
        production_ready = overall_score >= 80

        print(f"📊 OVERALL SCORE: {overall_score}/100 (Grade: {overall_grade})")
        print(f"{'─'*80}")
        print(f"✅ Production Ready: {'YES' if production_ready else 'NO (need 80+)'}")
        print(f"⚠️  Total Violations: {len(all_violations)}")
        print(f"⚠️  Total Warnings: {len(all_warnings)}")
        print(f"{'='*80}\n")

        return {
            'overall_score': overall_score,
            'overall_grade': overall_grade,
            'critic_scores': {k: v['score'] for k, v in results.items()},
            'total_violations': len(all_violations),
            'total_warnings': len(all_warnings),
            'prioritized_fixes': prioritized_fixes[:20],  # Top 20
            'violation_patterns': [],  # TODO: pattern analysis
            'production_ready': production_ready,
            'detailed_results': results
        }


if __name__ == '__main__':
    # Test the wrapper
    orchestrator = CriticOrchestrator()

    test_html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Test</title>
</head>
<body>
    <h1>Test Page</h1>
    <p>Simple test</p>
</body>
</html>"""

    result = orchestrator.analyze(test_html, "test")
    print(f"Test Score: {result['overall_score']}/100")
