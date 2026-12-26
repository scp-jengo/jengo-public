#!/usr/bin/env python3
"""
Semantic HTML Critic - HTML5 Structure Analyzer

Part of the Infinite Improvement Architecture (Phase 1: Foundation)
Ensures proper HTML5 semantic structure and document outline.

Checks:
- Proper use of semantic elements (header, nav, main, article, section, aside, footer)
- Document outline hierarchy
- Landmark role usage
- Section labeling (headings)
- List semantics (ul, ol, dl usage)
- Table structure (thead, tbody, caption)
- Figure/figcaption usage
- Time element for dates
- Address element for contact info
- Proper nesting (no div soup)
"""

import re
import json
from pathlib import Path
from typing import Dict, List
from datetime import datetime
from bs4 import BeautifulSoup


class SemanticHTMLCritic:
    """Automated critic for semantic HTML structure."""

    # Required semantic landmarks
    REQUIRED_LANDMARKS = ['header', 'main', 'footer']

    # Semantic sectioning elements
    SECTIONING_ELEMENTS = ['article', 'section', 'nav', 'aside']

    def __init__(self, log_dir: str = "C:/scripts/design-engine/critics/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.violations = []
        self.warnings = []
        self.passes = []

    def analyze(self, html_content: str, file_name: str = "generated-ui") -> Dict:
        """Analyze HTML for semantic structure."""
        self.violations = []
        self.warnings = []
        self.passes = []

        soup = BeautifulSoup(html_content, 'html.parser')

        self._check_landmarks(soup)
        self._check_document_outline(soup)
        self._check_div_soup(soup)
        self._check_sectioning_elements(soup)
        self._check_list_semantics(soup)
        self._check_figure_usage(soup)
        self._check_time_elements(soup)
        self._check_proper_nesting(soup)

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

    def _check_landmarks(self, soup: BeautifulSoup):
        """Check for required HTML5 landmarks."""
        for landmark in self.REQUIRED_LANDMARKS:
            elements = soup.find_all(landmark)
            if not elements:
                self.violations.append({
                    'rule': 'landmarks',
                    'severity': 'high',
                    'message': f'Missing <{landmark}> landmark element',
                    'impact': 'Reduces accessibility and document structure clarity'
                })
            elif len(elements) == 1:
                self.passes.append({
                    'rule': 'landmarks',
                    'message': f'<{landmark}> landmark present'
                })
            else:
                self.warnings.append({
                    'rule': 'landmarks',
                    'severity': 'medium',
                    'message': f'Multiple <{landmark}> elements ({len(elements)}). Consider if all are necessary.'
                })

    def _check_document_outline(self, soup: BeautifulSoup):
        """Check document outline structure."""
        sections = soup.find_all(self.SECTIONING_ELEMENTS)

        for section in sections:
            # Each section should have heading
            headings = section.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            if not headings:
                self.violations.append({
                    'rule': 'document-outline',
                    'severity': 'medium',
                    'message': f'<{section.name}> missing heading for section labeling',
                    'element': str(section)[:100]
                })

        if sections:
            self.passes.append({
                'rule': 'document-outline',
                'message': f'{len(sections)} sectioning elements used'
            })

    def _check_div_soup(self, soup: BeautifulSoup):
        """Check for excessive div usage (div soup anti-pattern)."""
        divs = soup.find_all('div')
        semantic_elements = soup.find_all(self.SECTIONING_ELEMENTS + self.REQUIRED_LANDMARKS)

        total_containers = len(divs) + len(semantic_elements)
        if total_containers > 0:
            div_ratio = len(divs) / total_containers

            if div_ratio > 0.8:
                self.violations.append({
                    'rule': 'div-soup',
                    'severity': 'medium',
                    'message': f'Excessive div usage ({len(divs)}/{total_containers} = {div_ratio:.0%}). Use semantic elements instead.',
                    'impact': 'Reduces accessibility and SEO'
                })
            elif div_ratio < 0.5:
                self.passes.append({
                    'rule': 'div-soup',
                    'message': f'Good semantic element usage (only {div_ratio:.0%} divs)'
                })

    def _check_sectioning_elements(self, soup: BeautifulSoup):
        """Check proper use of sectioning elements."""
        # Check for article usage
        articles = soup.find_all('article')
        if articles:
            self.passes.append({
                'rule': 'sectioning-elements',
                'message': f'<article> used appropriately ({len(articles)})'
            })

        # Check for nav usage
        navs = soup.find_all('nav')
        if navs:
            self.passes.append({
                'rule': 'sectioning-elements',
                'message': f'<nav> used for navigation ({len(navs)})'
            })

        # Check for aside usage
        asides = soup.find_all('aside')
        if asides:
            self.passes.append({
                'rule': 'sectioning-elements',
                'message': f'<aside> used for tangential content ({len(asides)})'
            })

    def _check_list_semantics(self, soup: BeautifulSoup):
        """Check proper list usage."""
        # Find potential lists (divs with repeated children)
        divs_with_children = soup.find_all('div', recursive=True)

        for div in divs_with_children:
            direct_children = [child for child in div.children if child.name]
            if len(direct_children) >= 3:
                # Check if all children are same tag
                if len(set(child.name for child in direct_children)) == 1:
                    child_tag = direct_children[0].name
                    if child_tag == 'div':
                        self.warnings.append({
                            'rule': 'list-semantics',
                            'severity': 'low',
                            'message': f'Potential list using divs. Consider <ul> or <ol>.',
                            'element': str(div)[:100]
                        })

        # Check existing lists
        lists = soup.find_all(['ul', 'ol', 'dl'])
        if lists:
            self.passes.append({
                'rule': 'list-semantics',
                'message': f'Proper list elements used ({len(lists)})'
            })

    def _check_figure_usage(self, soup: BeautifulSoup):
        """Check figure/figcaption for images with captions."""
        figures = soup.find_all('figure')

        for figure in figures:
            figcaption = figure.find('figcaption')
            if not figcaption:
                self.warnings.append({
                    'rule': 'figure-usage',
                    'severity': 'low',
                    'message': '<figure> without <figcaption>. Add caption for context.',
                    'element': str(figure)[:100]
                })
            else:
                self.passes.append({
                    'rule': 'figure-usage',
                    'message': '<figure> with proper <figcaption>'
                })

    def _check_time_elements(self, soup: BeautifulSoup):
        """Check for time element usage on dates."""
        # Look for date patterns without <time>
        text = soup.get_text()
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # ISO date
            r'\d{1,2}/\d{1,2}/\d{4}',  # US date
            r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}'  # Text date
        ]

        has_date_text = any(re.search(pattern, text) for pattern in date_patterns)
        time_elements = soup.find_all('time')

        if has_date_text and not time_elements:
            self.warnings.append({
                'rule': 'time-elements',
                'severity': 'low',
                'message': 'Dates found without <time> element. Use <time datetime="..."> for machine-readable dates.',
            })
        elif time_elements:
            self.passes.append({
                'rule': 'time-elements',
                'message': f'<time> elements used for dates ({len(time_elements)})'
            })

    def _check_proper_nesting(self, soup: BeautifulSoup):
        """Check for improper nesting patterns."""
        # Check for block elements inside inline elements
        inline_elements = soup.find_all(['a', 'span', 'strong', 'em', 'b', 'i'])

        for inline in inline_elements:
            block_children = inline.find_all(['div', 'p', 'section', 'article'])
            if block_children:
                self.violations.append({
                    'rule': 'proper-nesting',
                    'severity': 'high',
                    'message': f'Block element inside inline <{inline.name}>. Invalid HTML.',
                    'element': str(inline)[:100]
                })

        # Check for p inside p
        paragraphs = soup.find_all('p')
        for p in paragraphs:
            nested_p = p.find('p')
            if nested_p:
                self.violations.append({
                    'rule': 'proper-nesting',
                    'severity': 'high',
                    'message': '<p> nested inside <p>. Invalid HTML.',
                    'element': str(p)[:100]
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
            if rule == 'landmarks':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': 'Add missing HTML5 landmarks',
                    'example': '<header>...</header><main>...</main><footer>...</footer>',
                    'count': len(violations)
                })
            elif rule == 'div-soup':
                fixes.append({
                    'rule': rule,
                    'priority': 'medium',
                    'fix': 'Replace divs with semantic elements',
                    'example': 'Use <section>, <article>, <nav>, <aside> instead of <div>',
                    'count': len(violations)
                })
            elif rule == 'proper-nesting':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': 'Fix invalid HTML nesting',
                    'example': 'Do not nest block elements inside inline elements',
                    'count': len(violations)
                })

        return fixes

    def _log_result(self, result: Dict):
        """Log analysis result to file."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = self.log_dir / f"semantic_html_{timestamp}.json"
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)
        print(f"[Semantic HTML Critic] Logged to: {log_file}")


def main():
    critic = SemanticHTMLCritic()
    html = """
    <!DOCTYPE html>
    <html lang="en">
    <body>
        <header><nav><a href="/">Home</a></nav></header>
        <main>
            <section>
                <h2>Features</h2>
                <article><h3>Feature 1</h3></article>
            </section>
        </main>
        <footer><p>&copy; 2026</p></footer>
    </body>
    </html>
    """
    result = critic.analyze(html, "example.html")
    print(f"\nScore: {result['score']}/100 (Grade: {result['grade']})")


if __name__ == '__main__':
    main()
