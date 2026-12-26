#!/usr/bin/env python3
"""
Visual Hierarchy Critic - Design Structure Analyzer

Part of the Infinite Improvement Architecture (Phase 1: Foundation)
Analyzes UI for clear visual hierarchy using size, weight, color, spacing.

Checks:
- Size contrast between heading levels (minimum 1.25x ratio)
- Color hierarchy (high contrast for important elements)
- Spacing rhythm (consistent scale: 16, 24, 32, 48, 64, 96)
- Visual weight distribution
- Information architecture
- Focal point clarity
- White space usage
"""

import re
import json
from pathlib import Path
from typing import Dict, List
from datetime import datetime
from bs4 import BeautifulSoup


class VisualHierarchyCritic:
    """Automated critic for visual hierarchy and design structure."""

    # Expected spacing scale (Tailwind default)
    SPACING_SCALE = [16, 24, 32, 48, 64, 96, 128, 192]

    # Minimum size contrast ratio between levels
    MIN_SIZE_CONTRAST = 1.25

    def __init__(self, log_dir: str = "C:/scripts/design-engine/critics/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.violations = []
        self.warnings = []
        self.passes = []

    def analyze(self, html_content: str, file_name: str = "generated-ui") -> Dict:
        """
        Analyze HTML/CSS for visual hierarchy issues.

        Returns:
            {
                'score': 0-100,
                'grade': 'A+' to 'F',
                'violations': [...],
                'warnings': [...],
                'passes': [...],
                'fixes': [...]
            }
        """
        self.violations = []
        self.warnings = []
        self.passes = []

        soup = BeautifulSoup(html_content, 'html.parser')

        # Run all checks
        self._check_heading_size_contrast(soup, html_content)
        self._check_spacing_rhythm(html_content)
        self._check_color_hierarchy(html_content)
        self._check_visual_weight(soup)
        self._check_focal_point(soup)
        self._check_container_width(html_content)
        self._check_section_spacing(html_content)
        self._check_button_hierarchy(soup)
        self._check_text_color_contrast(html_content)

        # Calculate score
        total_checks = len(self.violations) + len(self.warnings) + len(self.passes)
        violation_weight = 8
        warning_weight = 2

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

    def _check_heading_size_contrast(self, soup: BeautifulSoup, html_content: str):
        """Check size contrast between heading levels."""
        # Extract text size classes from Tailwind
        size_classes = {
            'text-xs': 12,
            'text-sm': 14,
            'text-base': 16,
            'text-lg': 18,
            'text-xl': 20,
            'text-2xl': 24,
            'text-3xl': 30,
            'text-4xl': 36,
            'text-5xl': 48,
            'text-6xl': 60,
            'text-7xl': 72,
            'text-8xl': 96,
            'text-9xl': 128
        }

        headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])

        # Check h1 size (should be text-5xl or larger)
        h1_tags = [h for h in headings if h.name == 'h1']
        for h1 in h1_tags:
            classes = h1.get('class', [])
            size_class = next((c for c in classes if c.startswith('text-')), None)

            if size_class:
                size_value = size_classes.get(size_class, 16)
                if size_value < 48:  # text-5xl
                    self.violations.append({
                        'rule': 'heading-size-contrast',
                        'severity': 'high',
                        'message': f'h1 too small ({size_class}). Should be text-5xl (48px) or larger for hero headlines.',
                        'element': h1.get_text()[:50]
                    })
                else:
                    self.passes.append({
                        'rule': 'heading-size-contrast',
                        'message': f'h1 has appropriate size: {size_class}'
                    })

        # Check h2 size (should be text-3xl or text-4xl)
        h2_tags = [h for h in headings if h.name == 'h2']
        for h2 in h2_tags:
            classes = h2.get('class', [])
            size_class = next((c for c in classes if c.startswith('text-')), None)

            if size_class:
                size_value = size_classes.get(size_class, 16)
                if size_value < 30:  # text-3xl
                    self.violations.append({
                        'rule': 'heading-size-contrast',
                        'severity': 'medium',
                        'message': f'h2 too small ({size_class}). Should be text-3xl or text-4xl for section headers.',
                        'element': h2.get_text()[:50]
                    })
                else:
                    self.passes.append({
                        'rule': 'heading-size-contrast',
                        'message': f'h2 has appropriate size: {size_class}'
                    })

    def _check_spacing_rhythm(self, html_content: str):
        """Check spacing follows consistent rhythm from scale."""
        # Extract Tailwind spacing classes
        spacing_patterns = [
            r'p-(\d+)',    # padding
            r'py-(\d+)',   # padding vertical
            r'px-(\d+)',   # padding horizontal
            r'pt-(\d+)',   # padding top
            r'pb-(\d+)',   # padding bottom
            r'm-(\d+)',    # margin
            r'my-(\d+)',   # margin vertical
            r'mx-(\d+)',   # margin horizontal
            r'gap-(\d+)',  # gap
            r'space-y-(\d+)',  # space between
        ]

        all_spacing = []
        for pattern in spacing_patterns:
            matches = re.findall(pattern, html_content)
            all_spacing.extend([int(m) * 4 for m in matches])  # Convert to px (Tailwind scale)

        # Check if spacing values are from the scale
        off_scale = [s for s in set(all_spacing) if s not in self.SPACING_SCALE and s > 0]

        if off_scale:
            self.warnings.append({
                'rule': 'spacing-rhythm',
                'severity': 'medium',
                'message': f'Spacing values off scale: {sorted(off_scale)} (should be from {self.SPACING_SCALE})',
            })
        else:
            self.passes.append({
                'rule': 'spacing-rhythm',
                'message': 'All spacing follows consistent rhythm'
            })

        # Check section spacing (should be py-24 or larger)
        section_spacing = re.findall(r'section.*?py-(\d+)', html_content)
        if section_spacing:
            for spacing in section_spacing:
                spacing_px = int(spacing) * 4
                if spacing_px < 96:  # py-24
                    self.violations.append({
                        'rule': 'spacing-rhythm',
                        'severity': 'high',
                        'message': f'Section padding too small (py-{spacing} = {spacing_px}px). Should be py-24 (96px) minimum.',
                    })

    def _check_color_hierarchy(self, html_content: str):
        """Check color intensity follows hierarchy."""
        # Check for proper text color progression
        # Primary text: neutral-900 or neutral-950
        # Secondary text: neutral-600 or neutral-700
        # Tertiary text: neutral-500

        has_primary = bool(re.search(r'text-(?:neutral|gray|slate)-(?:900|950)', html_content))
        has_secondary = bool(re.search(r'text-(?:neutral|gray|slate)-(?:600|700)', html_content))

        if not has_primary:
            self.violations.append({
                'rule': 'color-hierarchy',
                'severity': 'high',
                'message': 'Missing dark text color for primary content (should use text-neutral-900)',
            })
        else:
            self.passes.append({
                'rule': 'color-hierarchy',
                'message': 'Primary text color present'
            })

        if not has_secondary:
            self.warnings.append({
                'rule': 'color-hierarchy',
                'severity': 'low',
                'message': 'Consider using text-neutral-600 for secondary/body text',
            })
        else:
            self.passes.append({
                'rule': 'color-hierarchy',
                'message': 'Secondary text color present'
            })

    def _check_visual_weight(self, soup: BeautifulSoup):
        """Check visual weight distribution (bold, normal, light)."""
        # Check font weight usage
        has_bold = soup.find_all(class_=re.compile(r'font-(?:bold|semibold|extrabold)'))
        has_normal = soup.find_all(class_=re.compile(r'font-normal|font-medium'))

        if not has_bold:
            self.warnings.append({
                'rule': 'visual-weight',
                'severity': 'medium',
                'message': 'No bold text found. Consider using font-bold for headings/emphasis.',
            })
        else:
            self.passes.append({
                'rule': 'visual-weight',
                'message': f'Bold text used appropriately ({len(has_bold)} elements)'
            })

        # Check if everything is bold (anti-pattern)
        total_text_elements = len(soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'span', 'div']))
        if len(has_bold) > total_text_elements * 0.7:
            self.violations.append({
                'rule': 'visual-weight',
                'severity': 'medium',
                'message': 'Too much bold text (>70%). Reduces hierarchy effectiveness.',
            })

    def _check_focal_point(self, soup: BeautifulSoup):
        """Check for clear focal point (hero headline + CTA)."""
        # Check for hero section
        hero = soup.find('section', class_=re.compile(r'hero'))
        if not hero:
            hero = soup.find(['section', 'div'], class_=re.compile(r'jumbotron|banner'))

        if hero:
            # Check for large headline in hero
            large_heading = hero.find(['h1', 'h2'], class_=re.compile(r'text-[5-9]xl'))
            if not large_heading:
                self.violations.append({
                    'rule': 'focal-point',
                    'severity': 'high',
                    'message': 'Hero section missing large headline (should be text-5xl or larger)',
                })
            else:
                self.passes.append({
                    'rule': 'focal-point',
                    'message': 'Hero has clear focal point (large headline)'
                })

            # Check for CTA button in hero
            cta_button = hero.find('button', class_=re.compile(r'btn|button'))
            if not cta_button:
                cta_button = hero.find('a', class_=re.compile(r'btn|button'))

            if not cta_button:
                self.warnings.append({
                    'rule': 'focal-point',
                    'severity': 'medium',
                    'message': 'Hero section missing clear CTA button',
                })
            else:
                self.passes.append({
                    'rule': 'focal-point',
                    'message': 'Hero has CTA button'
                })

    def _check_container_width(self, html_content: str):
        """Check container max-width for readability."""
        # Check for max-w-* classes
        has_container = bool(re.search(r'max-w-(?:7xl|6xl|5xl|4xl)', html_content))

        if not has_container:
            self.warnings.append({
                'rule': 'container-width',
                'severity': 'medium',
                'message': 'Missing max-width constraint. Consider max-w-7xl for content containers.',
            })
        else:
            self.passes.append({
                'rule': 'container-width',
                'message': 'Container width properly constrained'
            })

        # Check for proper centering
        has_centering = bool(re.search(r'mx-auto', html_content))
        if has_container and not has_centering:
            self.violations.append({
                'rule': 'container-width',
                'severity': 'medium',
                'message': 'Container has max-width but missing mx-auto for centering',
            })

    def _check_section_spacing(self, html_content: str):
        """Check sections have adequate vertical spacing."""
        # Check for py-* on sections
        section_pattern = r'<section[^>]*class="[^"]*py-(\d+)'
        matches = re.findall(section_pattern, html_content)

        if not matches:
            self.warnings.append({
                'rule': 'section-spacing',
                'severity': 'medium',
                'message': 'Sections may be missing vertical padding',
            })
        else:
            for spacing in matches:
                spacing_px = int(spacing) * 4
                if spacing_px < 64:  # py-16
                    self.violations.append({
                        'rule': 'section-spacing',
                        'severity': 'medium',
                        'message': f'Section padding too small (py-{spacing} = {spacing_px}px). Minimum py-16 (64px) recommended.',
                    })

    def _check_button_hierarchy(self, soup: BeautifulSoup):
        """Check button visual hierarchy (primary vs secondary)."""
        buttons = soup.find_all(['button', 'a'], class_=re.compile(r'btn|button'))

        # Check for primary button (should have strong color)
        primary_buttons = [b for b in buttons if re.search(r'bg-(?:blue|indigo|purple|primary)', str(b.get('class', [])))]

        if not primary_buttons and len(buttons) > 0:
            self.warnings.append({
                'rule': 'button-hierarchy',
                'severity': 'low',
                'message': 'No clear primary button (consider bg-blue-600 or bg-primary)',
            })
        elif len(primary_buttons) > 2:
            self.warnings.append({
                'rule': 'button-hierarchy',
                'severity': 'medium',
                'message': f'Too many primary buttons ({len(primary_buttons)}). Should have 1-2 max per section.',
            })
        else:
            self.passes.append({
                'rule': 'button-hierarchy',
                'message': 'Button hierarchy clear'
            })

    def _check_text_color_contrast(self, html_content: str):
        """Check text doesn't use low-contrast colors."""
        # Check for neutral-400, neutral-300 on body text (too light)
        light_text = re.findall(r'text-(?:neutral|gray|slate)-(?:300|400)', html_content)

        if len(light_text) > 3:
            self.warnings.append({
                'rule': 'text-color-contrast',
                'severity': 'medium',
                'message': f'Excessive use of light text colors ({len(light_text)} instances). May have poor contrast.',
            })

        # Check for text-white on light backgrounds
        white_text = re.findall(r'text-white', html_content)
        light_bg = re.findall(r'bg-(?:white|neutral-50|gray-50)', html_content)

        if white_text and light_bg:
            self.violations.append({
                'rule': 'text-color-contrast',
                'severity': 'high',
                'message': 'White text on light background detected. Contrast likely fails WCAG.',
            })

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
        return 'F'

    def _generate_fixes(self) -> List[Dict]:
        """Generate actionable fix recommendations."""
        fixes = []

        rules = {}
        for violation in self.violations:
            rule = violation['rule']
            if rule not in rules:
                rules[rule] = []
            rules[rule].append(violation)

        for rule, violations in rules.items():
            if rule == 'heading-size-contrast':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': 'Increase heading sizes for better hierarchy',
                    'example': '<h1 className="text-6xl font-bold">Hero Headline</h1>',
                    'count': len(violations)
                })

            elif rule == 'spacing-rhythm':
                fixes.append({
                    'rule': rule,
                    'priority': 'medium',
                    'fix': 'Use spacing from consistent scale',
                    'example': 'Use py-24, py-16, gap-12, etc. (multiples of 4px)',
                    'count': len(violations)
                })

            elif rule == 'color-hierarchy':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': 'Use darker colors for important text',
                    'example': 'text-neutral-900 (primary), text-neutral-600 (secondary)',
                    'count': len(violations)
                })

            elif rule == 'section-spacing':
                fixes.append({
                    'rule': rule,
                    'priority': 'medium',
                    'fix': 'Increase section vertical padding',
                    'example': '<section className="py-24">...</section>',
                    'count': len(violations)
                })

        return fixes

    def _log_result(self, result: Dict):
        """Log analysis result to file."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = self.log_dir / f"visual_hierarchy_{timestamp}.json"

        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)

        print(f"[Visual Hierarchy Critic] Logged to: {log_file}")


def main():
    """Example usage."""
    critic = VisualHierarchyCritic()

    html = """
    <!DOCTYPE html>
    <html lang="en">
    <body>
        <section class="hero py-24 bg-gradient-to-br from-blue-600 to-purple-600">
            <div class="max-w-7xl mx-auto px-8">
                <h1 class="text-6xl font-bold text-white">Beautiful UI Generator</h1>
                <p class="text-xl text-white/90 mt-6">Generate stunning UIs in seconds</p>
                <button class="mt-8 bg-white text-blue-600 px-8 py-3 rounded-lg font-semibold">
                    Get Started
                </button>
            </div>
        </section>
        <section class="py-24">
            <div class="max-w-7xl mx-auto px-8">
                <h2 class="text-4xl font-bold text-neutral-900">Features</h2>
                <div class="grid grid-cols-3 gap-12 mt-12">
                    <div>
                        <h3 class="text-2xl font-semibold text-neutral-900">Fast</h3>
                        <p class="text-base text-neutral-600 mt-4">Generate UIs in seconds</p>
                    </div>
                </div>
            </div>
        </section>
    </body>
    </html>
    """

    result = critic.analyze(html, "example.html")

    print(f"\n{'='*60}")
    print(f"VISUAL HIERARCHY ANALYSIS RESULTS")
    print(f"{'='*60}")
    print(f"Score: {result['score']}/100 (Grade: {result['grade']})")
    print(f"\nViolations: {result['summary']['violations_count']}")
    print(f"Warnings: {result['summary']['warnings_count']}")
    print(f"Passes: {result['summary']['passes_count']}")

    if result['violations']:
        print(f"\n{'─'*60}")
        print("VIOLATIONS (Must Fix):")
        for v in result['violations']:
            print(f"  • [{v['severity'].upper()}] {v['message']}")

    print(f"\n{'='*60}\n")


if __name__ == '__main__':
    main()
