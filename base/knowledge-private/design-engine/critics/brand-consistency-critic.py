#!/usr/bin/env python3
"""Brand Consistency Critic - Design System Adherence"""

import re
import json
from pathlib import Path
from typing import Dict
from datetime import datetime


class BrandConsistencyCritic:
    def __init__(self, log_dir: str = "C:/scripts/design-engine/critics/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.violations, self.warnings, self.passes = [], [], []

    def analyze(self, html_content: str, file_name: str = "generated-ui") -> Dict:
        self.violations, self.warnings, self.passes = [], [], []

        self._check_color_consistency(html_content)
        self._check_typography_scale(html_content)
        self._check_spacing_consistency(html_content)
        self._check_border_radius(html_content)

        deductions = len(self.violations) * 6 + len(self.warnings) * 2
        score = max(0, 100 - deductions)

        result = {
            'file_name': file_name,
            'timestamp': datetime.now().isoformat(),
            'score': score,
            'grade': 'A' if score >= 90 else 'B' if score >= 80 else 'C' if score >= 70 else 'F',
            'violations': self.violations,
            'warnings': self.warnings,
            'passes': self.passes,
            'fixes': [],
            'summary': {
                'violations_count': len(self.violations),
                'warnings_count': len(self.warnings),
                'passes_count': len(self.passes)
            }
        }

        self._log_result(result)
        return result

    def _check_color_consistency(self, html_content: str):
        color_classes = re.findall(r'(bg|text|border)-(blue|purple|indigo|pink|red)-(\d+)', html_content)
        if color_classes:
            color_families = set(c[1] for c in color_classes)
            if len(color_families) <= 3:
                self.passes.append({'rule': 'color-consistency', 'message': f'{len(color_families)} color families used'})
            else:
                self.warnings.append({
                    'rule': 'color-consistency',
                    'severity': 'medium',
                    'message': f'Too many color families ({len(color_families)}). Stick to 2-3 for consistency.'
                })

    def _check_typography_scale(self, html_content: str):
        text_sizes = re.findall(r'text-(xs|sm|base|lg|xl|2xl|3xl|4xl|5xl|6xl|7xl|8xl|9xl)', html_content)
        if len(set(text_sizes)) >= 4:
            self.passes.append({'rule': 'typography-scale', 'message': 'Good typography scale usage'})

    def _check_spacing_consistency(self, html_content: str):
        spacing = re.findall(r'(p|m|gap)-(\d+)', html_content)
        if spacing:
            values = [int(s[1]) for s in spacing]
            scale = [0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 56, 64]
            off_scale = [v for v in set(values) if v not in scale]
            if not off_scale:
                self.passes.append({'rule': 'spacing-consistency', 'message': 'All spacing from scale'})
            else:
                self.warnings.append({
                    'rule': 'spacing-consistency',
                    'severity': 'low',
                    'message': f'Off-scale spacing: {off_scale}'
                })

    def _check_border_radius(self, html_content: str):
        has_rounded = 'rounded' in html_content
        if has_rounded:
            self.passes.append({'rule': 'border-radius', 'message': 'Consistent border radius'})

    def _log_result(self, result: Dict):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        with open(self.log_dir / f"brand_{timestamp}.json", 'w') as f:
            json.dump(result, f, indent=2)


def main():
    critic = BrandConsistencyCritic()
    html = '<div class="bg-blue-600 text-white rounded-lg p-8 text-2xl">Brand</div>'
    result = critic.analyze(html, "test.html")
    print(f"Score: {result['score']}/100")


if __name__ == '__main__':
    main()
