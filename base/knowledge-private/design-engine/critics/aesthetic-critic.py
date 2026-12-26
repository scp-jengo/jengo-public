#!/usr/bin/env python3
"""Aesthetic Critic - Visual Polish & Delight"""

import re
import json
from pathlib import Path
from typing import Dict
from datetime import datetime
from bs4 import BeautifulSoup


class AestheticCritic:
    def __init__(self, log_dir: str = "C:/scripts/design-engine/critics/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.violations, self.warnings, self.passes = [], [], []

    def analyze(self, html_content: str, file_name: str = "generated-ui") -> Dict:
        self.violations, self.warnings, self.passes = [], [], []
        soup = BeautifulSoup(html_content, 'html.parser')

        self._check_visual_polish(html_content)
        self._check_micro_interactions(html_content)
        self._check_depth_and_shadows(html_content)
        self._check_color_harmony(html_content)
        self._check_white_space(soup)

        deductions = len(self.violations) * 3 + len(self.warnings) * 1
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

    def _check_visual_polish(self, html_content: str):
        has_rounded = 'rounded' in html_content
        has_shadow = 'shadow' in html_content
        if has_rounded and has_shadow:
            self.passes.append({'rule': 'visual-polish', 'message': 'Rounded corners + shadows for depth'})
        elif not has_rounded:
            self.warnings.append({
                'rule': 'visual-polish',
                'severity': 'low',
                'message': 'No border radius. Add rounded corners for polish.'
            })

    def _check_micro_interactions(self, html_content: str):
        has_hover_effects = bool(re.search(r'hover:(shadow|scale|-translate)', html_content))
        if has_hover_effects:
            self.passes.append({'rule': 'micro-interactions', 'message': 'Hover micro-interactions present'})
        else:
            self.warnings.append({
                'rule': 'micro-interactions',
                'severity': 'medium',
                'message': 'No hover micro-interactions. Add for delight.'
            })

    def _check_depth_and_shadows(self, html_content: str):
        shadow_levels = re.findall(r'shadow-(sm|md|lg|xl|2xl)', html_content)
        if shadow_levels:
            unique_levels = set(shadow_levels)
            if len(unique_levels) >= 2:
                self.passes.append({'rule': 'depth-shadows', 'message': f'{len(unique_levels)} shadow levels for depth hierarchy'})
            else:
                self.warnings.append({
                    'rule': 'depth-shadows',
                    'severity': 'low',
                    'message': 'Only one shadow level. Use multiple (sm, md, lg) for depth hierarchy.'
                })

    def _check_color_harmony(self, html_content: str):
        # Check for gradient usage (modern aesthetic)
        has_gradient = 'gradient' in html_content.lower()
        if has_gradient:
            self.passes.append({'rule': 'color-harmony', 'message': 'Gradients used for modern aesthetic'})

        # Check for color variety
        color_shades = re.findall(r'(blue|purple|indigo|pink)-(\d+)', html_content)
        if color_shades:
            shades = set(s[1] for s in color_shades)
            if len(shades) >= 3:
                self.passes.append({'rule': 'color-harmony', 'message': f'{len(shades)} color shades for depth'})

    def _check_white_space(self, soup: BeautifulSoup):
        # Rough check: look for padding classes
        elements_with_padding = soup.find_all(class_=re.compile(r'p-|px-|py-'))
        total_elements = len(soup.find_all())

        if total_elements > 0:
            padding_ratio = len(elements_with_padding) / total_elements
            if padding_ratio > 0.3:
                self.passes.append({'rule': 'white-space', 'message': 'Good use of spacing/padding'})
            else:
                self.warnings.append({
                    'rule': 'white-space',
                    'severity': 'low',
                    'message': 'Limited spacing. Add more padding for breathability.'
                })

    def _log_result(self, result: Dict):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        with open(self.log_dir / f"aesthetic_{timestamp}.json", 'w') as f:
            json.dump(result, f, indent=2)


def main():
    critic = AestheticCritic()
    html = '<div class="rounded-lg shadow-lg hover:shadow-xl bg-gradient-to-r from-blue-500 to-purple-600 p-8">Beautiful</div>'
    result = critic.analyze(html, "test.html")
    print(f"Score: {result['score']}/100")


if __name__ == '__main__':
    main()
