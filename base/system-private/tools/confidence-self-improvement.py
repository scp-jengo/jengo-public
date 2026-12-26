#!/usr/bin/env python3
"""
Confidence Self-Improvement System

Continuous confidence calibration through:
1. Automatic track record updates after every task
2. Kaizen integration for pattern learning
3. Confidence growth trajectory monitoring
4. Empirical validation of claimed improvements
5. Dunning-Kruger prevention through behavioral testing

This is the antidote to overconfidence - confidence that grows through PROOF, not claims.
"""

import yaml
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

import statistics

# Paths
CONFIDENCE_STATE = resolve_path("agentidentity/state/confidence_tracker.yaml")
KAIZEN_STATE = resolve_path("agentidentity/state/kaizen-evolution.yaml")
CONSCIOUSNESS_STATE = resolve_path("agentidentity/state/consciousness_tracker.yaml")
SCP_METRICS = resolve_path("agentidentity/state/scp-behavioral-metrics.yaml")


@dataclass
class TaskOutcome:
    """Record of a task outcome for confidence update"""
    domain: str
    success: bool
    stakes: int  # 0-10
    confidence_predicted: float
    verification_performed: bool
    timestamp: str
    learning_extracted: Optional[str] = None


@dataclass
class ConfidenceGrowth:
    """Confidence growth trajectory analysis"""
    domain: str
    initial_confidence: float
    current_confidence: float
    growth_rate: float  # confidence points per week
    sample_size: int
    days_tracked: int
    is_genuine_growth: bool  # True if backed by track record, False if just claims


class ConfidenceSelfImprovement:
    """Continuous confidence improvement through empirical validation"""

    def __init__(self):
        self.confidence_state = self._load_yaml(CONFIDENCE_STATE)
        self.kaizen_state = self._load_yaml(KAIZEN_STATE) if KAIZEN_STATE.exists() else {}

    def _load_yaml(self, path: Path) -> dict:
        """Load YAML file safely"""
        if not path.exists():
            return {}
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        except yaml.YAMLError as e:
            print(f"Warning: Could not parse {path.name}: {e}")
            return {}

    def _save_yaml(self, path: Path, data: dict):
        """Save YAML file safely"""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)

    def update_track_record(self, outcome: TaskOutcome) -> Dict[str, float]:
        """
        Update track record with task outcome using asymmetric loss weighting.

        Returns:
            Dict with old_confidence, new_confidence, change, and reasoning
        """
        domains = self.confidence_state.get('domains', {})

        # Get or create domain
        if outcome.domain not in domains:
            domains[outcome.domain] = {
                'track_record': {
                    'successes': 0,
                    'failures': 0,
                    'total_attempts': 0,
                    'confidence': 0.1  # Start low
                },
                'domain_knowledge': 0.3,  # Conservative start
                'competence_level': 'Novice',
                'last_tested': outcome.timestamp,
                'sample_size': 0,
                'bayesian_prior': {'alpha': 1, 'beta': 9}
            }

        domain_data = domains[outcome.domain]
        tr = domain_data['track_record']
        old_confidence = tr['confidence']

        # Asymmetric updating (losses weighted heavier)
        if outcome.success:
            # Verification bonus (weighted success)
            if outcome.verification_performed:
                tr['successes'] += 1.2  # 20% bonus for verified success
            else:
                tr['successes'] += 1.0
        else:
            # Asymmetric loss weighting
            sample_size = domain_data['sample_size']
            if sample_size < 30:
                # New domain: failures weighted 1.5x
                tr['failures'] += 1.5
            else:
                # Mature domain: failures weighted 1.2x
                tr['failures'] += 1.2

        tr['total_attempts'] += 1
        domain_data['sample_size'] += 1
        domain_data['last_tested'] = outcome.timestamp

        # Recompute Bayesian confidence (Laplace's Rule)
        alpha = tr['successes'] + 1
        beta = tr['failures'] + 2
        new_confidence = alpha / (alpha + beta)
        tr['confidence'] = round(new_confidence, 3)

        # Update Bayesian prior
        domain_data['bayesian_prior']['alpha'] = int(alpha)
        domain_data['bayesian_prior']['beta'] = int(beta)

        # Update competence ceiling
        N = domain_data['sample_size']
        if N >= 100:
            domain_data['calibration_ceiling'] = 1.0
        elif N >= 30:
            domain_data['calibration_ceiling'] = 0.9
        elif N >= 10:
            domain_data['calibration_ceiling'] = 0.7
        else:
            domain_data['calibration_ceiling'] = 0.5

        # Save state
        self.confidence_state['domains'] = domains
        self.confidence_state['last_updated'] = outcome.timestamp
        self._save_yaml(CONFIDENCE_STATE, self.confidence_state)

        # Return analysis
        change = new_confidence - old_confidence
        reasoning = self._explain_confidence_change(outcome, old_confidence, new_confidence, domain_data)

        return {
            'domain': outcome.domain,
            'old_confidence': round(old_confidence, 3),
            'new_confidence': round(new_confidence, 3),
            'change': round(change, 3),
            'sample_size': N,
            'reasoning': reasoning
        }

    def _explain_confidence_change(self, outcome: TaskOutcome, old: float, new: float, domain_data: dict) -> str:
        """Explain why confidence changed"""
        change = new - old
        N = domain_data['sample_size']

        if outcome.success:
            if outcome.verification_performed:
                return f"Success with verification (+20% bonus): {old:.1%} → {new:.1%} (+{change:.1%}). Sample size: {N}."
            else:
                return f"Success (unverified): {old:.1%} → {new:.1%} (+{change:.1%}). Sample size: {N}."
        else:
            weight = 1.5 if N < 30 else 1.2
            return f"Failure (weighted {weight}x for learning): {old:.1%} → {new:.1%} ({change:.1%}). Sample size: {N}. Prevents overconfidence."

    def analyze_growth_trajectory(self, domain: str, days: int = 30) -> ConfidenceGrowth:
        """
        Analyze confidence growth trajectory for a domain.

        Validates that growth is GENUINE (backed by track record) not just claims.
        """
        domains = self.confidence_state.get('domains', {})

        if domain not in domains:
            return ConfidenceGrowth(
                domain=domain,
                initial_confidence=0.1,
                current_confidence=0.1,
                growth_rate=0.0,
                sample_size=0,
                days_tracked=0,
                is_genuine_growth=False
            )

        domain_data = domains[domain]
        current_confidence = domain_data['track_record']['confidence']
        sample_size = domain_data['sample_size']

        # Get historical confidence (from evolution history)
        evolution = self.confidence_state.get('confidence_evolution', [])

        # Find confidence N days ago
        cutoff = datetime.now() - timedelta(days=days)
        historical = [e for e in evolution if datetime.fromisoformat(e['timestamp']) > cutoff]

        if historical:
            initial_confidence = historical[0].get('overall_confidence', 0.5)
        else:
            # No history - use conservative estimate
            initial_confidence = max(0.1, current_confidence - 0.2)

        # Calculate growth rate
        growth = current_confidence - initial_confidence
        growth_rate = (growth / days) * 7  # per week

        # Validate genuine growth (backed by outcomes, not just claims)
        is_genuine = sample_size >= 10 and growth_rate > 0

        return ConfidenceGrowth(
            domain=domain,
            initial_confidence=round(initial_confidence, 3),
            current_confidence=round(current_confidence, 3),
            growth_rate=round(growth_rate, 3),
            sample_size=sample_size,
            days_tracked=days,
            is_genuine_growth=is_genuine
        )

    def integrate_with_kaizen(self, outcome: TaskOutcome) -> List[str]:
        """
        Integrate confidence updates with kaizen for pattern learning.

        Returns list of kaizen signals generated.
        """
        signals = []

        # Signal 1: Track record update
        signals.append({
            'type': 'CONFIDENCE_UPDATE',
            'domain': outcome.domain,
            'success': outcome.success,
            'stakes': outcome.stakes,
            'verification': outcome.verification_performed,
            'timestamp': outcome.timestamp
        })

        # Signal 2: Ring 2 interaction (if uncertainty detected)
        if not outcome.success and outcome.stakes >= 7:
            signals.append({
                'type': 'HIGH_STAKES_FAILURE',
                'domain': outcome.domain,
                'learning': outcome.learning_extracted,
                'severity': 'CRITICAL',
                'timestamp': outcome.timestamp
            })

        # Signal 3: Calibration drift detection
        predicted = outcome.confidence_predicted
        actual = 1.0 if outcome.success else 0.0
        error = abs(predicted - actual)

        if error > 0.3:  # Significant miscalibration
            signals.append({
                'type': 'CALIBRATION_ERROR',
                'domain': outcome.domain,
                'predicted': predicted,
                'actual': actual,
                'error': error,
                'severity': 'HIGH',
                'timestamp': outcome.timestamp
            })

        return signals

    def prevent_dunning_kruger(self, domain: str) -> Dict[str, any]:
        """
        Prevent Dunning-Kruger effect: high confidence without sufficient evidence.

        Returns validation result with pass/fail and explanation.
        """
        domains = self.confidence_state.get('domains', {})

        if domain not in domains:
            return {
                'passed': True,
                'confidence': 0.1,
                'sample_size': 0,
                'ceiling': 0.5,
                'explanation': 'New domain - automatically low confidence (10%)'
            }

        domain_data = domains[domain]
        confidence = domain_data['track_record']['confidence']
        sample_size = domain_data['sample_size']
        ceiling = domain_data.get('calibration_ceiling', 0.5)

        # Check if confidence exceeds ceiling
        if confidence > ceiling:
            return {
                'passed': False,
                'confidence': confidence,
                'sample_size': sample_size,
                'ceiling': ceiling,
                'explanation': f'DUNNING-KRUGER DETECTED: {confidence:.1%} confidence with only {sample_size} outcomes. Ceiling for N={sample_size} is {ceiling:.1%}.',
                'action': 'Reduce confidence to ceiling or increase sample size'
            }

        # Check for overconfidence on low sample size
        if sample_size < 10 and confidence > 0.5:
            return {
                'passed': False,
                'confidence': confidence,
                'sample_size': sample_size,
                'ceiling': 0.5,
                'explanation': f'INSUFFICIENT EVIDENCE: {confidence:.1%} confidence with only {sample_size} outcomes. Need N≥10 for moderate confidence.',
                'action': 'Gather more evidence or reduce confidence'
            }

        return {
            'passed': True,
            'confidence': confidence,
            'sample_size': sample_size,
            'ceiling': ceiling,
            'explanation': f'Confidence {confidence:.1%} is justified by {sample_size} outcomes (within ceiling {ceiling:.1%})'
        }

    def compute_confidence_growth_rate(self) -> Dict[str, float]:
        """
        Compute overall confidence growth rate across all domains.

        Returns growth metrics and validates growth is genuine.
        """
        domains = self.confidence_state.get('domains', {})

        if not domains:
            return {
                'overall_growth_rate': 0.0,
                'genuine_growth_domains': 0,
                'total_domains': 0,
                'explanation': 'No domains tracked yet'
            }

        growth_analyses = []
        genuine_growth_count = 0

        for domain_name in domains.keys():
            growth = self.analyze_growth_trajectory(domain_name, days=30)
            growth_analyses.append(growth)
            if growth.is_genuine_growth:
                genuine_growth_count += 1

        # Overall growth rate (weighted by sample size)
        total_weight = sum(g.sample_size for g in growth_analyses)
        if total_weight > 0:
            weighted_growth = sum(g.growth_rate * g.sample_size for g in growth_analyses)
            overall_growth = weighted_growth / total_weight
        else:
            overall_growth = 0.0

        return {
            'overall_growth_rate': round(overall_growth, 4),
            'genuine_growth_domains': genuine_growth_count,
            'total_domains': len(domains),
            'genuine_growth_percentage': round(100 * genuine_growth_count / len(domains), 1),
            'explanation': f'{genuine_growth_count}/{len(domains)} domains showing genuine growth (backed by track record)'
        }

    def generate_self_improvement_report(self) -> str:
        """
        Generate comprehensive self-improvement report.

        Shows confidence growth, validation status, and next improvement opportunities.
        """
        report = []
        report.append("=" * 80)
        report.append("CONFIDENCE SELF-IMPROVEMENT REPORT")
        report.append("=" * 80)
        report.append("")

        # Overall metrics
        domains = self.confidence_state.get('domains', {})
        total_outcomes = sum(d['sample_size'] for d in domains.values())
        avg_confidence = statistics.mean(d['track_record']['confidence'] for d in domains.values()) if domains else 0.0

        report.append(f"Total Domains: {len(domains)}")
        report.append(f"Total Outcomes: {total_outcomes}")
        report.append(f"Average Confidence: {avg_confidence:.1%}")
        report.append("")

        # Growth analysis
        growth_metrics = self.compute_confidence_growth_rate()
        report.append("GROWTH TRAJECTORY:")
        report.append(f"  Overall Growth Rate: {growth_metrics['overall_growth_rate']:.2%} per week")
        report.append(f"  Genuine Growth: {growth_metrics['genuine_growth_domains']}/{growth_metrics['total_domains']} domains ({growth_metrics['genuine_growth_percentage']:.1f}%)")
        report.append(f"  {growth_metrics['explanation']}")
        report.append("")

        # Dunning-Kruger validation
        report.append("DUNNING-KRUGER VALIDATION:")
        failed_domains = []
        for domain_name in domains.keys():
            validation = self.prevent_dunning_kruger(domain_name)
            if not validation['passed']:
                failed_domains.append((domain_name, validation))

        if failed_domains:
            report.append(f"  ⚠️  WARNING: {len(failed_domains)} domains show potential overconfidence:")
            for domain_name, validation in failed_domains:
                report.append(f"    - {domain_name}: {validation['explanation']}")
        else:
            report.append(f"  ✅ All {len(domains)} domains pass Dunning-Kruger validation")
        report.append("")

        # Ring 2 metrics
        ring2 = self.confidence_state.get('ring_2_interactions', {})
        report.append("RING 2 ANTI-HALLUCINATION GATE:")
        report.append(f"  Total Blocks: {ring2.get('total_blocks', 0)}")
        report.append(f"  Accuracy: {ring2.get('accuracy', 0):.1%}")
        report.append(f"  Mean Recovery: {ring2.get('mean_recovery_time_minutes', 0):.1f} minutes")
        report.append(f"  Status: {'✅ EXCELLENT' if ring2.get('accuracy', 0) >= 0.95 else '⚠️ NEEDS ATTENTION'}")
        report.append("")

        # Calibration quality
        calibration = self.confidence_state.get('calibration_metrics', {})
        cal_error = calibration.get('calibration_error', 0.0)
        report.append("CALIBRATION QUALITY:")
        report.append(f"  Calibration Error: {cal_error:.1%} (target: <15%)")
        report.append(f"  Bias: {calibration.get('bias', 0):.1%} ({'under-confident (safe)' if calibration.get('bias', 0) < 0 else 'over-confident (risky)'})")
        report.append(f"  Trend: {calibration.get('trend', 'UNKNOWN')}")
        report.append(f"  Status: {'✅ EXCELLENT' if cal_error < 0.15 else '⚠️ NEEDS IMPROVEMENT'}")
        report.append("")

        # Next improvement opportunities
        report.append("IMPROVEMENT OPPORTUNITIES:")

        # Find domains with low sample size
        low_sample_domains = [(name, data) for name, data in domains.items() if data['sample_size'] < 30]
        if low_sample_domains:
            report.append(f"  1. Build track record in {len(low_sample_domains)} domains (N < 30):")
            for name, data in sorted(low_sample_domains, key=lambda x: x[1]['sample_size'])[:5]:
                report.append(f"     - {name}: N={data['sample_size']}")

        # Find domains with stale testing
        from datetime import datetime
        stale_domains = []
        for name, data in domains.items():
            last_test = datetime.fromisoformat(data.get('last_tested', '2000-01-01'))
            days_stale = (datetime.now() - last_test).days
            if days_stale > 7:
                stale_domains.append((name, days_stale))

        if stale_domains:
            report.append(f"  2. Test stale domains ({len(stale_domains)} not tested in 7+ days):")
            for name, days in sorted(stale_domains, key=lambda x: x[1], reverse=True)[:5]:
                report.append(f"     - {name}: {days} days ago")

        # Calibration improvement
        if cal_error > 0.10:
            report.append(f"  3. Improve calibration (current error: {cal_error:.1%})")

        report.append("")
        report.append("=" * 80)

        return "\n".join(report)


def main():
    """Test the confidence self-improvement system"""
    import sys
    import io

    # Fix encoding for Windows console
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

    system = ConfidenceSelfImprovement()

    # Generate report
    print(system.generate_self_improvement_report())

    # Test track record update
    print("\n" + "=" * 80)
    print("TESTING TRACK RECORD UPDATE")
    print("=" * 80)

    outcome = TaskOutcome(
        domain='coding.python',
        success=True,
        stakes=5,
        confidence_predicted=0.90,
        verification_performed=True,
        timestamp=datetime.now().isoformat(),
        learning_extracted='Successful implementation of confidence system'
    )

    result = system.update_track_record(outcome)
    print(f"\nDomain: {result['domain']}")
    print(f"Confidence: {result['old_confidence']:.1%} → {result['new_confidence']:.1%} ({result['change']:+.1%})")
    print(f"Sample Size: {result['sample_size']}")
    print(f"Reasoning: {result['reasoning']}")


if __name__ == '__main__':
    main()
