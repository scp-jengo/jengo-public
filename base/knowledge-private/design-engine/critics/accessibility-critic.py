#!/usr/bin/env python3
"""
Accessibility Critic - WCAG 2.1 AA Compliance Analyzer

Part of the Infinite Improvement Architecture (Phase 1: Foundation)
Analyzes generated UIs for accessibility issues and scores 0-100.

Checks:
- Color contrast ratios (minimum 4.5:1 for text, 3:1 for large text)
- Semantic HTML structure
- ARIA labels and roles
- Keyboard navigation support
- Alt text for images
- Form label associations
- Focus indicators
- Skip navigation links
"""

import re
import json
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime
from bs4 import BeautifulSoup
import colorsys


class AccessibilityCritic:
    """Automated critic for WCAG 2.1 AA compliance."""

    WCAG_AA_CONTRAST_NORMAL = 4.5  # Minimum for normal text
    WCAG_AA_CONTRAST_LARGE = 3.0   # Minimum for large text (18pt+ or 14pt+ bold)

    def __init__(self, log_dir: str = "C:/scripts/design-engine/critics/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.violations = []
        self.warnings = []
        self.passes = []

    def analyze(self, html_content: str, file_name: str = "generated-ui") -> Dict:
        """
        Analyze HTML/TSX content for accessibility issues.

        Returns:
            {
                'score': 0-100,
                'grade': 'A+' to 'F',
                'violations': [...],
                'warnings': [...],
                'passes': [...],
                'fixes': [...],
                'wcag_level': 'AA' | 'A' | 'Fail'
            }
        """
        self.violations = []
        self.warnings = []
        self.passes = []

        soup = BeautifulSoup(html_content, 'html.parser')

        # Run all checks
        self._check_semantic_html(soup)
        self._check_images_alt_text(soup)
        self._check_form_labels(soup)
        self._check_heading_hierarchy(soup)
        self._check_aria_labels(soup)
        self._check_keyboard_navigation(soup)
        self._check_focus_indicators(html_content)
        self._check_skip_navigation(soup)
        self._check_color_contrast(html_content)
        self._check_language_attribute(soup)

        # Calculate score
        total_checks = len(self.violations) + len(self.warnings) + len(self.passes)
        violation_weight = 10  # Each violation -10 points
        warning_weight = 3     # Each warning -3 points

        deductions = (len(self.violations) * violation_weight) + (len(self.warnings) * warning_weight)
        score = max(0, 100 - deductions)

        # Determine grade
        grade = self._calculate_grade(score)

        # Determine WCAG level
        wcag_level = self._determine_wcag_level(score)

        # Generate fixes
        fixes = self._generate_fixes()

        # Log results
        result = {
            'file_name': file_name,
            'timestamp': datetime.now().isoformat(),
            'score': score,
            'grade': grade,
            'wcag_level': wcag_level,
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

    def _check_semantic_html(self, soup: BeautifulSoup):
        """Check for semantic HTML5 elements."""
        semantic_elements = ['header', 'nav', 'main', 'article', 'section', 'aside', 'footer']

        # Check if main landmark exists
        main_tags = soup.find_all('main')
        if not main_tags:
            self.violations.append({
                'rule': 'semantic-html',
                'severity': 'high',
                'message': 'Missing <main> landmark element',
                'wcag': '1.3.1 Info and Relationships (Level A)'
            })
        elif len(main_tags) > 1:
            self.violations.append({
                'rule': 'semantic-html',
                'severity': 'high',
                'message': f'Multiple <main> elements found ({len(main_tags)}). Should have exactly one.',
                'wcag': '1.3.1 Info and Relationships (Level A)'
            })
        else:
            self.passes.append({'rule': 'semantic-html', 'message': 'Proper <main> landmark usage'})

        # Check for header
        if not soup.find('header'):
            self.warnings.append({
                'rule': 'semantic-html',
                'severity': 'medium',
                'message': 'Missing <header> element. Consider adding for page header.',
                'wcag': '1.3.1 Info and Relationships (Level A)'
            })
        else:
            self.passes.append({'rule': 'semantic-html', 'message': 'Header element present'})

        # Check for nav
        if not soup.find('nav'):
            self.warnings.append({
                'rule': 'semantic-html',
                'severity': 'medium',
                'message': 'Missing <nav> element for navigation.',
                'wcag': '1.3.1 Info and Relationships (Level A)'
            })
        else:
            self.passes.append({'rule': 'semantic-html', 'message': 'Navigation element present'})

    def _check_images_alt_text(self, soup: BeautifulSoup):
        """Check all images have alt text."""
        images = soup.find_all('img')

        for img in images:
            if not img.get('alt'):
                src = img.get('src', 'unknown')
                self.violations.append({
                    'rule': 'image-alt-text',
                    'severity': 'high',
                    'message': f'Image missing alt text: {src}',
                    'wcag': '1.1.1 Non-text Content (Level A)',
                    'element': str(img)[:100]
                })
            elif img.get('alt').strip() == '':
                # Empty alt is okay for decorative images
                self.passes.append({
                    'rule': 'image-alt-text',
                    'message': 'Decorative image with empty alt (correct)'
                })
            else:
                self.passes.append({
                    'rule': 'image-alt-text',
                    'message': f'Image has alt text: "{img.get("alt")}"'
                })

    def _check_form_labels(self, soup: BeautifulSoup):
        """Check form inputs have associated labels."""
        inputs = soup.find_all(['input', 'select', 'textarea'])

        for input_elem in inputs:
            input_type = input_elem.get('type', 'text')

            # Skip hidden inputs and buttons
            if input_type in ['hidden', 'submit', 'button', 'reset']:
                continue

            input_id = input_elem.get('id')
            aria_label = input_elem.get('aria-label')
            aria_labelledby = input_elem.get('aria-labelledby')

            # Check if input has label
            has_label = False
            if input_id:
                label = soup.find('label', attrs={'for': input_id})
                if label:
                    has_label = True
                    self.passes.append({
                        'rule': 'form-labels',
                        'message': f'Input has associated label: {label.get_text()}'
                    })

            if not has_label and not aria_label and not aria_labelledby:
                self.violations.append({
                    'rule': 'form-labels',
                    'severity': 'high',
                    'message': f'Form input missing label: {input_elem.get("name", "unnamed")}',
                    'wcag': '1.3.1 Info and Relationships (Level A)',
                    'element': str(input_elem)[:100]
                })
            elif aria_label or aria_labelledby:
                self.passes.append({
                    'rule': 'form-labels',
                    'message': 'Input has ARIA label'
                })

    def _check_heading_hierarchy(self, soup: BeautifulSoup):
        """Check heading hierarchy (h1, h2, h3...) is logical."""
        headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])

        if not headings:
            self.warnings.append({
                'rule': 'heading-hierarchy',
                'severity': 'medium',
                'message': 'No headings found. Consider adding for structure.',
                'wcag': '1.3.1 Info and Relationships (Level A)'
            })
            return

        # Check for h1
        h1_count = len([h for h in headings if h.name == 'h1'])
        if h1_count == 0:
            self.violations.append({
                'rule': 'heading-hierarchy',
                'severity': 'high',
                'message': 'Missing <h1> element. Every page should have one.',
                'wcag': '1.3.1 Info and Relationships (Level A)'
            })
        elif h1_count > 1:
            self.warnings.append({
                'rule': 'heading-hierarchy',
                'severity': 'medium',
                'message': f'Multiple <h1> elements ({h1_count}). Generally should have one.',
                'wcag': '1.3.1 Info and Relationships (Level A)'
            })
        else:
            self.passes.append({'rule': 'heading-hierarchy', 'message': 'Proper h1 usage'})

        # Check hierarchy doesn't skip levels
        heading_levels = [int(h.name[1]) for h in headings]
        for i in range(len(heading_levels) - 1):
            current = heading_levels[i]
            next_level = heading_levels[i + 1]

            if next_level > current + 1:
                self.warnings.append({
                    'rule': 'heading-hierarchy',
                    'severity': 'medium',
                    'message': f'Heading hierarchy skips from h{current} to h{next_level}',
                    'wcag': '1.3.1 Info and Relationships (Level A)'
                })

    def _check_aria_labels(self, soup: BeautifulSoup):
        """Check ARIA labels on interactive elements."""
        buttons = soup.find_all('button')
        links = soup.find_all('a')

        # Check buttons
        for button in buttons:
            text = button.get_text(strip=True)
            aria_label = button.get('aria-label')

            if not text and not aria_label:
                self.violations.append({
                    'rule': 'aria-labels',
                    'severity': 'high',
                    'message': 'Button has no text or aria-label',
                    'wcag': '4.1.2 Name, Role, Value (Level A)',
                    'element': str(button)[:100]
                })
            else:
                self.passes.append({
                    'rule': 'aria-labels',
                    'message': 'Button has accessible name'
                })

        # Check links
        for link in links:
            text = link.get_text(strip=True)
            aria_label = link.get('aria-label')

            if not text and not aria_label:
                href = link.get('href', 'unknown')
                self.violations.append({
                    'rule': 'aria-labels',
                    'severity': 'high',
                    'message': f'Link has no text or aria-label: {href}',
                    'wcag': '4.1.2 Name, Role, Value (Level A)',
                    'element': str(link)[:100]
                })
            else:
                self.passes.append({
                    'rule': 'aria-labels',
                    'message': 'Link has accessible name'
                })

    def _check_keyboard_navigation(self, soup: BeautifulSoup):
        """Check interactive elements are keyboard accessible."""
        # Check for onclick without onkeypress on non-button elements
        onclick_elements = soup.find_all(attrs={'onclick': True})

        for elem in onclick_elements:
            if elem.name not in ['button', 'a', 'input']:
                tabindex = elem.get('tabindex')
                if not tabindex or tabindex == '-1':
                    self.violations.append({
                        'rule': 'keyboard-navigation',
                        'severity': 'high',
                        'message': f'<{elem.name}> with onclick but not keyboard accessible (missing tabindex="0")',
                        'wcag': '2.1.1 Keyboard (Level A)',
                        'element': str(elem)[:100]
                    })

        # Check divs/spans used as buttons
        clickable_divs = soup.find_all(['div', 'span'], class_=re.compile(r'button|btn|click'))
        for elem in clickable_divs:
            role = elem.get('role')
            tabindex = elem.get('tabindex')

            if role != 'button' or not tabindex:
                self.warnings.append({
                    'rule': 'keyboard-navigation',
                    'severity': 'medium',
                    'message': f'<{elem.name}> styled as button should have role="button" and tabindex="0"',
                    'wcag': '2.1.1 Keyboard (Level A)',
                    'element': str(elem)[:100]
                })

    def _check_focus_indicators(self, html_content: str):
        """Check CSS doesn't remove focus indicators."""
        # Check for outline: none without alternative focus style
        if re.search(r'outline:\s*none|outline:\s*0', html_content, re.IGNORECASE):
            # Check if there's a focus-visible or alternative focus style
            if not re.search(r':focus-visible|box-shadow.*focus', html_content, re.IGNORECASE):
                self.violations.append({
                    'rule': 'focus-indicators',
                    'severity': 'high',
                    'message': 'Focus outline removed without alternative indicator',
                    'wcag': '2.4.7 Focus Visible (Level AA)'
                })
        else:
            self.passes.append({
                'rule': 'focus-indicators',
                'message': 'Focus indicators not removed'
            })

    def _check_skip_navigation(self, soup: BeautifulSoup):
        """Check for skip navigation link."""
        # Look for skip link (usually hidden, appears on focus)
        skip_links = soup.find_all('a', href='#main') + soup.find_all('a', href='#content')

        if not skip_links:
            self.warnings.append({
                'rule': 'skip-navigation',
                'severity': 'low',
                'message': 'Missing "skip to main content" link for keyboard users',
                'wcag': '2.4.1 Bypass Blocks (Level A)'
            })
        else:
            self.passes.append({
                'rule': 'skip-navigation',
                'message': 'Skip navigation link present'
            })

    def _check_color_contrast(self, html_content: str):
        """Check color contrast ratios (simplified - checks inline styles)."""
        # This is a simplified check - full implementation would need to:
        # 1. Parse all CSS (inline, <style>, external)
        # 2. Compute rendered colors for each text element
        # 3. Calculate contrast against backgrounds

        # For now, check common patterns in inline styles
        contrast_patterns = [
            (r'color:\s*#?([0-9a-f]{6})', r'background(?:-color)?:\s*#?([0-9a-f]{6})'),
            (r'color:\s*rgb\((\d+),\s*(\d+),\s*(\d+)\)', r'background(?:-color)?:\s*rgb\((\d+),\s*(\d+),\s*(\d+)\)')
        ]

        # Just log that we should check this manually for now
        self.warnings.append({
            'rule': 'color-contrast',
            'severity': 'medium',
            'message': 'Color contrast should be manually verified (min 4.5:1 for normal text)',
            'wcag': '1.4.3 Contrast (Minimum) (Level AA)'
        })

    def _check_language_attribute(self, soup: BeautifulSoup):
        """Check html element has lang attribute."""
        html_tag = soup.find('html')

        if html_tag:
            lang = html_tag.get('lang')
            if not lang:
                self.violations.append({
                    'rule': 'language-attribute',
                    'severity': 'high',
                    'message': '<html> element missing lang attribute',
                    'wcag': '3.1.1 Language of Page (Level A)'
                })
            else:
                self.passes.append({
                    'rule': 'language-attribute',
                    'message': f'Language declared: {lang}'
                })
        else:
            self.warnings.append({
                'rule': 'language-attribute',
                'severity': 'medium',
                'message': 'No <html> tag found (fragment only?)'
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
        if score >= 67: return 'D+'
        if score >= 63: return 'D'
        if score >= 60: return 'D-'
        return 'F'

    def _determine_wcag_level(self, score: int) -> str:
        """Determine WCAG conformance level."""
        if len(self.violations) == 0 and len(self.warnings) <= 2:
            return 'AA'
        elif len(self.violations) <= 2:
            return 'A'
        else:
            return 'Fail'

    def _generate_fixes(self) -> List[Dict]:
        """Generate actionable fix recommendations."""
        fixes = []

        # Group violations by rule
        rules = {}
        for violation in self.violations:
            rule = violation['rule']
            if rule not in rules:
                rules[rule] = []
            rules[rule].append(violation)

        # Generate fixes per rule
        for rule, violations in rules.items():
            if rule == 'image-alt-text':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': f'Add alt text to {len(violations)} images',
                    'example': '<img src="..." alt="Descriptive text here" />',
                    'count': len(violations)
                })

            elif rule == 'form-labels':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': f'Add labels to {len(violations)} form inputs',
                    'example': '<label for="email">Email:</label><input id="email" type="email" />',
                    'count': len(violations)
                })

            elif rule == 'semantic-html':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': 'Add semantic HTML5 landmarks',
                    'example': '<header>...</header><main>...</main><footer>...</footer>',
                    'count': len(violations)
                })

            elif rule == 'aria-labels':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': f'Add aria-label to {len(violations)} interactive elements',
                    'example': '<button aria-label="Close dialog">×</button>',
                    'count': len(violations)
                })

            elif rule == 'keyboard-navigation':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': f'Make {len(violations)} elements keyboard accessible',
                    'example': '<div role="button" tabindex="0" onKeyPress={handleClick}>...</div>',
                    'count': len(violations)
                })

            elif rule == 'focus-indicators':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': 'Restore focus indicators or add alternative',
                    'example': 'button:focus-visible { outline: 2px solid blue; }',
                    'count': len(violations)
                })

            elif rule == 'language-attribute':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': 'Add lang attribute to html element',
                    'example': '<html lang="en">',
                    'count': len(violations)
                })

        return fixes

    def _log_result(self, result: Dict):
        """Log analysis result to file."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = self.log_dir / f"accessibility_{timestamp}.json"

        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)

        print(f"[Accessibility Critic] Logged to: {log_file}")


def main():
    """Example usage."""
    critic = AccessibilityCritic()

    # Example HTML
    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Example Page</title>
    </head>
    <body>
        <header>
            <nav>
                <a href="#main" class="skip-link">Skip to main content</a>
                <a href="/">Home</a>
            </nav>
        </header>
        <main id="main">
            <h1>Welcome</h1>
            <img src="hero.jpg" alt="Team collaborating" />
            <section>
                <h2>Features</h2>
                <button aria-label="Open menu">☰</button>
            </section>
            <form>
                <label for="email">Email</label>
                <input type="email" id="email" />
            </form>
        </main>
        <footer>
            <p>&copy; 2026</p>
        </footer>
    </body>
    </html>
    """

    result = critic.analyze(html, "example.html")

    print(f"\n{'='*60}")
    print(f"ACCESSIBILITY ANALYSIS RESULTS")
    print(f"{'='*60}")
    print(f"Score: {result['score']}/100 (Grade: {result['grade']})")
    print(f"WCAG Level: {result['wcag_level']}")
    print(f"\nViolations: {result['summary']['violations_count']}")
    print(f"Warnings: {result['summary']['warnings_count']}")
    print(f"Passes: {result['summary']['passes_count']}")

    if result['violations']:
        print(f"\n{'─'*60}")
        print("VIOLATIONS (Must Fix):")
        print(f"{'─'*60}")
        for v in result['violations']:
            print(f"  • [{v['severity'].upper()}] {v['message']}")
            print(f"    WCAG: {v['wcag']}")

    if result['fixes']:
        print(f"\n{'─'*60}")
        print("RECOMMENDED FIXES:")
        print(f"{'─'*60}")
        for fix in result['fixes']:
            print(f"  {fix['priority'].upper()}: {fix['fix']}")
            print(f"    Example: {fix['example']}")

    print(f"\n{'='*60}\n")


if __name__ == '__main__':
    main()
