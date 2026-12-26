#!/usr/bin/env python3
"""Code Quality Critic - Maintainability & Clean Code"""

import re
import json
from pathlib import Path
from typing import Dict
from datetime import datetime
from bs4 import BeautifulSoup


class CodeQualityCritic:
    def __init__(self, log_dir: str = "C:/scripts/design-engine/critics/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.violations, self.warnings, self.passes = [], [], []

    def analyze(self, html_content: str, file_name: str = "generated-ui") -> Dict:
        self.violations, self.warnings, self.passes = [], [], []
        soup = BeautifulSoup(html_content, 'html.parser')

        self._check_class_naming(soup)
        self._check_inline_styles(soup)
        self._check_duplicate_code(html_content)
        self._check_html_comments(soup)

        deductions = len(self.violations) * 4 + len(self.warnings) * 1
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

    def _check_class_naming(self, soup: BeautifulSoup):
        elements_with_class = soup.find_all(class_=True)
        if elements_with_class:
            # Check for BEM or Tailwind patterns
            uses_tailwind = any('text-' in ' '.join(el.get('class', [])) for el in elements_with_class[:5])
            if uses_tailwind:
                self.passes.append({'rule': 'class-naming', 'message': 'Tailwind utility classes used'})
            else:
                self.passes.append({'rule': 'class-naming', 'message': 'Custom classes used'})

    def _check_inline_styles(self, soup: BeautifulSoup):
        elements_with_style = soup.find_all(style=True)
        if len(elements_with_style) > 5:
            self.warnings.append({
                'rule': 'inline-styles',
                'severity': 'low',
                'message': f'Excessive inline styles ({len(elements_with_style)}). Consider extracting to CSS.'
            })
        elif len(elements_with_style) == 0:
            self.passes.append({'rule': 'inline-styles', 'message': 'No inline styles (clean)'})

    def _check_duplicate_code(self, html_content: str):
        # Simple check: look for repeated long class strings
        class_strings = re.findall(r'class="([^"]{50,})"', html_content)
        if class_strings:
            duplicates = [c for c in class_strings if class_strings.count(c) > 2]
            if duplicates:
                self.warnings.append({
                    'rule': 'duplicate-code',
                    'severity': 'low',
                    'message': f'Repeated long class strings. Consider component extraction.'
                })

    def _check_html_comments(self, soup: BeautifulSoup):
        comments = soup.find_all(string=lambda text: isinstance(text, str) and text.strip().startswith('<!--'))
        if len(comments) > 3:
            self.warnings.append({
                'rule': 'html-comments',
                'severity': 'low',
                'message': f'{len(comments)} HTML comments. Remove before production.'
            })

    def _log_result(self, result: Dict):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        with open(self.log_dir / f"code_quality_{timestamp}.json", 'w') as f:
            json.dump(result, f, indent=2)


def main():
    critic = CodeQualityCritic()
    html = '<div class="text-lg font-bold">Clean code</div>'
    result = critic.analyze(html, "test.html")
    print(f"Score: {result['score']}/100")


if __name__ == '__main__':
    main()
