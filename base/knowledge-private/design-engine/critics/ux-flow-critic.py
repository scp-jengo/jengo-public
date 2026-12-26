#!/usr/bin/env python3
"""UX Flow Critic - User Journey & Conversion"""

import re
import json
from pathlib import Path
from typing import Dict
from datetime import datetime
from bs4 import BeautifulSoup


class UXFlowCritic:
    def __init__(self, log_dir: str = "C:/scripts/design-engine/critics/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.violations, self.warnings, self.passes = [], [], []

    def analyze(self, html_content: str, file_name: str = "generated-ui") -> Dict:
        self.violations, self.warnings, self.passes = [], [], []
        soup = BeautifulSoup(html_content, 'html.parser')

        self._check_cta_clarity(soup)
        self._check_visual_hierarchy_for_conversion(soup)
        self._check_form_ux(soup)
        self._check_navigation_clarity(soup)

        deductions = len(self.violations) * 5 + len(self.warnings) * 2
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

    def _check_cta_clarity(self, soup: BeautifulSoup):
        buttons = soup.find_all('button')
        links_as_buttons = soup.find_all('a', class_=re.compile(r'btn|button'))
        total_ctas = len(buttons) + len(links_as_buttons)

        if total_ctas == 0:
            self.violations.append({
                'rule': 'cta-clarity',
                'severity': 'high',
                'message': 'No clear CTAs found. Add prominent call-to-action buttons.'
            })
        elif total_ctas >= 1:
            self.passes.append({'rule': 'cta-clarity', 'message': f'{total_ctas} CTAs present'})

    def _check_visual_hierarchy_for_conversion(self, soup: BeautifulSoup):
        hero = soup.find(['section', 'div'], class_=re.compile(r'hero'))
        if hero:
            h1 = hero.find('h1')
            button = hero.find('button') or hero.find('a', class_=re.compile(r'btn'))
            if h1 and button:
                self.passes.append({'rule': 'visual-hierarchy-conversion', 'message': 'Hero has headline + CTA'})
            else:
                self.warnings.append({
                    'rule': 'visual-hierarchy-conversion',
                    'severity': 'medium',
                    'message': 'Hero missing headline or CTA'
                })

    def _check_form_ux(self, soup: BeautifulSoup):
        forms = soup.find_all('form')
        for form in forms:
            labels = form.find_all('label')
            inputs = form.find_all(['input', 'select', 'textarea'])
            if len(labels) == len(inputs):
                self.passes.append({'rule': 'form-ux', 'message': 'Form has proper labels'})
            else:
                self.warnings.append({
                    'rule': 'form-ux',
                    'severity': 'medium',
                    'message': 'Form labels/inputs mismatch'
                })

    def _check_navigation_clarity(self, soup: BeautifulSoup):
        nav = soup.find('nav')
        if nav:
            links = nav.find_all('a')
            if 2 <= len(links) <= 7:
                self.passes.append({'rule': 'navigation-clarity', 'message': f'{len(links)} nav links'})
            elif len(links) > 7:
                self.warnings.append({
                    'rule': 'navigation-clarity',
                    'severity': 'low',
                    'message': f'Too many nav links ({len(links)}). Consider dropdown/mobile menu.'
                })

    def _log_result(self, result: Dict):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        with open(self.log_dir / f"ux_flow_{timestamp}.json", 'w') as f:
            json.dump(result, f, indent=2)


def main():
    critic = UXFlowCritic()
    html = '<section class="hero"><h1>Title</h1><button>Get Started</button></section>'
    result = critic.analyze(html, "test.html")
    print(f"Score: {result['score']}/100")


if __name__ == '__main__':
    main()
