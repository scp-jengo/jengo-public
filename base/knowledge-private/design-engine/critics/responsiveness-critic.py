#!/usr/bin/env python3
"""
Responsiveness Critic - Mobile/Tablet/Desktop Analyzer

Part of the Infinite Improvement Architecture (Phase 1: Foundation)
Ensures UIs work across all device sizes.

Checks:
- Viewport meta tag
- Mobile-first breakpoints (sm, md, lg, xl, 2xl)
- Flexible layouts (grid, flexbox)
- Responsive images (srcset, sizes)
- Touch target sizes (minimum 44x44px)
- Text readability on mobile
- Container width constraints
- Responsive spacing
"""

import re
import json
from pathlib import Path
from typing import Dict, List
from datetime import datetime
from bs4 import BeautifulSoup


class ResponsivenessCritic:
    """Automated critic for responsive design."""

    MIN_TOUCH_TARGET = 44  # px
    BREAKPOINTS = ['sm:', 'md:', 'lg:', 'xl:', '2xl:']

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

        self._check_viewport_meta(soup)
        self._check_breakpoint_usage(html_content)
        self._check_flexible_layouts(html_content)
        self._check_responsive_images(soup)
        self._check_touch_targets(soup, html_content)
        self._check_text_sizing(html_content)
        self._check_responsive_spacing(html_content)

        total_checks = len(self.violations) + len(self.warnings) + len(self.passes)
        violation_weight = 10
        warning_weight = 3

        deductions = (len(self.violations) * violation_weight) + (len(self.warnings) * warning_weight)
        score = max(0, 100 - deductions)
        grade = self._calculate_grade(score)
        fixes = self._generate_fixes()

        result = {
            'file_name': file_name,
            'timestamp': datetime.now().isoformat(),
            'score': score,
            'grade': grade,
            'violations': self.violations,
            'warnings': self.warnings,
            'passes': self.passes,
            'fixes': fixes,
            'summary': {
                'total_checks': total_checks,
                'violations_count': len(self.violations),
                'warnings_count': len(self.warnings),
                'passes_count': len(self.passes)
            }
        }

        self._log_result(result)
        return result

    def _check_viewport_meta(self, soup: BeautifulSoup):
        """Check for viewport meta tag."""
        viewport = soup.find('meta', attrs={'name': 'viewport'})

        if not viewport:
            self.violations.append({
                'rule': 'viewport-meta',
                'severity': 'critical',
                'message': 'Missing viewport meta tag. Mobile rendering will be broken.',
                'example': '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
            })
        else:
            content = viewport.get('content', '')
            if 'width=device-width' in content and 'initial-scale=1' in content:
                self.passes.append({
                    'rule': 'viewport-meta',
                    'message': 'Proper viewport meta tag'
                })
            else:
                self.warnings.append({
                    'rule': 'viewport-meta',
                    'severity': 'high',
                    'message': 'Viewport meta tag incomplete. Should include width=device-width, initial-scale=1.0'
                })

    def _check_breakpoint_usage(self, html_content: str):
        """Check for responsive breakpoint usage."""
        breakpoints_used = [bp for bp in self.BREAKPOINTS if bp in html_content]

        if not breakpoints_used:
            self.violations.append({
                'rule': 'breakpoint-usage',
                'severity': 'high',
                'message': 'No responsive breakpoints found (sm:, md:, lg:, etc.)',
                'impact': 'UI will not adapt to different screen sizes'
            })
        elif len(breakpoints_used) >= 2:
            self.passes.append({
                'rule': 'breakpoint-usage',
                'message': f'Responsive breakpoints used: {", ".join(breakpoints_used)}'
            })
        else:
            self.warnings.append({
                'rule': 'breakpoint-usage',
                'severity': 'medium',
                'message': f'Only {len(breakpoints_used)} breakpoint used. Consider adding more for better responsiveness.'
            })

    def _check_flexible_layouts(self, html_content: str):
        """Check for flexible layout systems."""
        has_grid = 'grid' in html_content or 'grid-cols' in html_content
        has_flex = 'flex' in html_content or 'flex-row' in html_content or 'flex-col' in html_content

        if not has_grid and not has_flex:
            self.violations.append({
                'rule': 'flexible-layouts',
                'severity': 'high',
                'message': 'No flexible layout system (grid/flexbox) detected',
                'impact': 'Layout likely rigid and not responsive'
            })
        else:
            if has_grid:
                self.passes.append({
                    'rule': 'flexible-layouts',
                    'message': 'CSS Grid used for flexible layouts'
                })
            if has_flex:
                self.passes.append({
                    'rule': 'flexible-layouts',
                    'message': 'Flexbox used for flexible layouts'
                })

    def _check_responsive_images(self, soup: BeautifulSoup):
        """Check images have responsive attributes."""
        images = soup.find_all('img')

        for img in images:
            srcset = img.get('srcset')
            if srcset:
                self.passes.append({
                    'rule': 'responsive-images',
                    'message': 'Image has srcset for responsive delivery'
                })
            else:
                # Skip icons/small images
                src = img.get('src', '')
                if not any(x in src.lower() for x in ['icon', 'logo', 'avatar']):
                    self.warnings.append({
                        'rule': 'responsive-images',
                        'severity': 'low',
                        'message': f'Image without srcset: {src[:50]}',
                        'recommendation': 'Add srcset for different screen densities'
                    })

    def _check_touch_targets(self, soup: BeautifulSoup, html_content: str):
        """Check touch target sizes."""
        # Look for buttons/links with small padding
        buttons = soup.find_all(['button', 'a'])

        for button in buttons:
            classes = ' '.join(button.get('class', []))
            # Check for padding classes (rough check)
            has_padding = any(x in classes for x in ['p-', 'px-', 'py-'])

            if not has_padding:
                self.warnings.append({
                    'rule': 'touch-targets',
                    'severity': 'medium',
                    'message': 'Interactive element may have insufficient padding for touch',
                    'element': str(button)[:100],
                    'recommendation': 'Minimum 44x44px touch target (use py-3 px-6)'
                })

    def _check_text_sizing(self, html_content: str):
        """Check text doesn't use fixed pixel sizes."""
        # Check for font-size in px (anti-pattern for responsive)
        fixed_font_sizes = re.findall(r'font-size:\s*(\d+)px', html_content)

        if fixed_font_sizes:
            self.warnings.append({
                'rule': 'text-sizing',
                'severity': 'low',
                'message': f'Fixed pixel font sizes found: {set(fixed_font_sizes)}',
                'recommendation': 'Use relative units (rem, em) or Tailwind text classes'
            })
        else:
            self.passes.append({
                'rule': 'text-sizing',
                'message': 'Text uses responsive sizing (no fixed px)'
            })

    def _check_responsive_spacing(self, html_content: str):
        """Check for responsive spacing modifiers."""
        # Look for responsive padding/margin
        responsive_spacing = re.findall(r'(sm|md|lg|xl|2xl):(p|m|py|px|my|mx)-', html_content)

        if responsive_spacing:
            self.passes.append({
                'rule': 'responsive-spacing',
                'message': f'Responsive spacing used ({len(responsive_spacing)} instances)'
            })
        else:
            self.warnings.append({
                'rule': 'responsive-spacing',
                'severity': 'low',
                'message': 'No responsive spacing detected. Consider sm:py-12 md:py-24 for sections.'
            })

    def _calculate_grade(self, score: int) -> str:
        if score >= 97: return 'A+'
        if score >= 93: return 'A'
        if score >= 90: return 'A-'
        if score >= 87: return 'B+'
        if score >= 83: return 'B'
        if score >= 80: return 'B-'
        if score >= 77: return 'C+'
        if score >= 73: return 'C'
        if score >= 70: return 'C-'
        return 'F'

    def _generate_fixes(self) -> List[Dict]:
        fixes = []
        rules = {}
        for violation in self.violations:
            rule = violation['rule']
            if rule not in rules:
                rules[rule] = []
            rules[rule].append(violation)

        for rule, violations in rules.items():
            if rule == 'viewport-meta':
                fixes.append({
                    'rule': rule,
                    'priority': 'critical',
                    'fix': 'Add viewport meta tag to <head>',
                    'example': '<meta name="viewport" content="width=device-width, initial-scale=1.0">',
                    'count': len(violations)
                })
            elif rule == 'breakpoint-usage':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': 'Add responsive breakpoints',
                    'example': 'text-base md:text-lg lg:text-xl, py-12 md:py-16 lg:py-24',
                    'count': len(violations)
                })

        return fixes

    def _log_result(self, result: Dict):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = self.log_dir / f"responsiveness_{timestamp}.json"
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)
        print(f"[Responsiveness Critic] Logged to: {log_file}")


def main():
    critic = ResponsivenessCritic()
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body class="p-4 md:p-8 lg:p-12">
        <h1 class="text-2xl md:text-4xl lg:text-6xl">Responsive</h1>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <div class="flex">Content</div>
        </div>
    </body>
    </html>
    """
    result = critic.analyze(html, "example.html")
    print(f"\nScore: {result['score']}/100 (Grade: {result['grade']})")


if __name__ == '__main__':
    main()
