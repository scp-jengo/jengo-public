#!/usr/bin/env python3
"""
Animation Critic - Motion & Interaction Analyzer

Checks: Smooth transitions, hover states, meaningful motion, performance
"""

import re
import json
from pathlib import Path
from typing import Dict, List
from datetime import datetime
from bs4 import BeautifulSoup


class AnimationCritic:
    def __init__(self, log_dir: str = "C:/scripts/design-engine/critics/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.violations = []
        self.warnings = []
        self.passes = []

    def analyze(self, html_content: str, file_name: str = "generated-ui") -> Dict:
        self.violations = []
        self.warnings = []
        self.passes = []

        soup = BeautifulSoup(html_content, 'html.parser')

        self._check_hover_states(html_content)
        self._check_transitions(html_content)
        self._check_animation_performance(html_content)
        self._check_focus_states(html_content)
        self._check_animation_duration(html_content)

        total_checks = len(self.violations) + len(self.warnings) + len(self.passes)
        deductions = (len(self.violations) * 7) + (len(self.warnings) * 2)
        score = max(0, 100 - deductions)

        result = {
            'file_name': file_name,
            'timestamp': datetime.now().isoformat(),
            'score': score,
            'grade': self._calculate_grade(score),
            'violations': self.violations,
            'warnings': self.warnings,
            'passes': self.passes,
            'fixes': self._generate_fixes(),
            'summary': {
                'total_checks': total_checks,
                'violations_count': len(self.violations),
                'warnings_count': len(self.warnings),
                'passes_count': len(self.passes)
            }
        }

        self._log_result(result)
        return result

    def _check_hover_states(self, html_content: str):
        has_hover = 'hover:' in html_content
        if not has_hover:
            self.violations.append({
                'rule': 'hover-states',
                'severity': 'high',
                'message': 'No hover states found. Interactive elements need hover feedback.',
                'example': 'hover:shadow-lg hover:-translate-y-1'
            })
        else:
            self.passes.append({'rule': 'hover-states', 'message': 'Hover states present'})

    def _check_transitions(self, html_content: str):
        has_transition = 'transition' in html_content
        if not has_transition:
            self.warnings.append({
                'rule': 'transitions',
                'severity': 'medium',
                'message': 'No transitions found. Add smooth state changes.',
                'example': 'transition-all duration-200'
            })
        else:
            self.passes.append({'rule': 'transitions', 'message': 'Transitions used'})

    def _check_animation_performance(self, html_content: str):
        uses_transform = 'transform' in html_content or 'translate' in html_content
        animates_layout = re.search(r'(transition|animation).*(width|height|top|left|margin)', html_content)

        if animates_layout:
            self.violations.append({
                'rule': 'animation-performance',
                'severity': 'medium',
                'message': 'Animating layout properties (width/height/position). Use transform instead.',
                'example': 'Use transform: scale() instead of animating width/height'
            })
        elif uses_transform:
            self.passes.append({'rule': 'animation-performance', 'message': 'GPU-accelerated animations'})

    def _check_focus_states(self, html_content: str):
        has_focus = 'focus:' in html_content or 'focus-visible:' in html_content
        if has_focus:
            self.passes.append({'rule': 'focus-states', 'message': 'Focus states present'})
        else:
            self.warnings.append({
                'rule': 'focus-states',
                'severity': 'low',
                'message': 'No focus states. Add for keyboard users.',
                'example': 'focus:ring-2 focus:ring-blue-500'
            })

    def _check_animation_duration(self, html_content: str):
        durations = re.findall(r'duration-(\d+)', html_content)
        if durations:
            avg_duration = sum(int(d) for d in durations) / len(durations)
            if 150 <= avg_duration <= 300:
                self.passes.append({'rule': 'animation-duration', 'message': f'Good duration: ~{avg_duration:.0f}ms'})
            else:
                self.warnings.append({
                    'rule': 'animation-duration',
                    'severity': 'low',
                    'message': f'Animation duration {avg_duration:.0f}ms may feel too slow/fast. Aim for 150-300ms.'
                })

    def _calculate_grade(self, score: int) -> str:
        if score >= 93: return 'A'
        if score >= 85: return 'B'
        if score >= 70: return 'C'
        return 'F'

    def _generate_fixes(self) -> List[Dict]:
        fixes = []
        for violation in self.violations:
            fixes.append({
                'rule': violation['rule'],
                'priority': violation['severity'],
                'fix': violation['message'],
                'example': violation.get('example', '')
            })
        return fixes

    def _log_result(self, result: Dict):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = self.log_dir / f"animation_{timestamp}.json"
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)


def main():
    critic = AnimationCritic()
    html = '<div class="hover:shadow-lg hover:-translate-y-1 transition-all duration-200">Button</div>'
    result = critic.analyze(html, "test.html")
    print(f"Score: {result['score']}/100")


if __name__ == '__main__':
    main()
