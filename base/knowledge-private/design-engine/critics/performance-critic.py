#!/usr/bin/env python3
"""
Performance Critic - Web Performance Analyzer

Part of the Infinite Improvement Architecture (Phase 1: Foundation)
Analyzes generated UIs for performance best practices.

Checks:
- Image optimization (format, lazy loading, srcset)
- Bundle size concerns (excessive inline styles/scripts)
- Render-blocking resources
- Layout shift prevention (aspect-ratio, dimensions)
- Critical CSS patterns
- Preload hints for critical resources
- Font loading strategies
- Animation performance (GPU acceleration)
"""

import re
import json
from pathlib import Path
from typing import Dict, List
from datetime import datetime
from bs4 import BeautifulSoup


class PerformanceCritic:
    """Automated critic for web performance optimization."""

    MAX_INLINE_CSS_KB = 10  # Maximum inline CSS size
    MAX_INLINE_JS_KB = 5    # Maximum inline JS size

    def __init__(self, log_dir: str = "C:/scripts/design-engine/critics/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.violations = []
        self.warnings = []
        self.passes = []

    def analyze(self, html_content: str, file_name: str = "generated-ui") -> Dict:
        """
        Analyze HTML for performance issues.

        Returns:
            {
                'score': 0-100,
                'grade': 'A+' to 'F',
                'violations': [...],
                'warnings': [...],
                'passes': [...],
                'fixes': [...],
                'lighthouse_estimate': {...}
            }
        """
        self.violations = []
        self.warnings = []
        self.passes = []

        soup = BeautifulSoup(html_content, 'html.parser')

        # Run all checks
        self._check_image_optimization(soup)
        self._check_lazy_loading(soup)
        self._check_responsive_images(soup)
        self._check_layout_shift_prevention(soup)
        self._check_inline_resources_size(html_content, soup)
        self._check_render_blocking(soup)
        self._check_preload_hints(soup)
        self._check_font_loading(soup, html_content)
        self._check_animation_performance(html_content)
        self._check_critical_css(html_content)

        # Calculate score
        total_checks = len(self.violations) + len(self.warnings) + len(self.passes)
        violation_weight = 10
        warning_weight = 3

        deductions = (len(self.violations) * violation_weight) + (len(self.warnings) * warning_weight)
        score = max(0, 100 - deductions)

        grade = self._calculate_grade(score)
        fixes = self._generate_fixes()
        lighthouse_estimate = self._estimate_lighthouse_scores(score)

        result = {
            'file_name': file_name,
            'timestamp': datetime.now().isoformat(),
            'score': score,
            'grade': grade,
            'violations': self.violations,
            'warnings': self.warnings,
            'passes': self.passes,
            'fixes': fixes,
            'lighthouse_estimate': lighthouse_estimate,
            'summary': {
                'total_checks': total_checks,
                'violations_count': len(self.violations),
                'warnings_count': len(self.warnings),
                'passes_count': len(self.passes)
            }
        }

        self._log_result(result)

        return result

    def _check_image_optimization(self, soup: BeautifulSoup):
        """Check images are properly optimized."""
        images = soup.find_all('img')

        for img in images:
            src = img.get('src', '')

            # Check for modern image formats
            if src and not any(fmt in src.lower() for fmt in ['webp', 'avif']):
                self.warnings.append({
                    'rule': 'image-optimization',
                    'severity': 'medium',
                    'message': f'Image not using modern format (WebP/AVIF): {src[:50]}',
                    'recommendation': 'Use WebP with JPEG fallback for better compression'
                })

            # Check for width/height attributes (prevents layout shift)
            width = img.get('width')
            height = img.get('height')

            if not width or not height:
                self.violations.append({
                    'rule': 'image-optimization',
                    'severity': 'high',
                    'message': f'Image missing width/height attributes: {src[:50]}',
                    'impact': 'Causes Cumulative Layout Shift (CLS)'
                })

            # Check for inline base64 (anti-pattern for large images)
            if 'data:image' in src and len(src) > 1000:
                self.violations.append({
                    'rule': 'image-optimization',
                    'severity': 'high',
                    'message': f'Large base64 image embedded inline ({len(src)} chars)',
                    'impact': 'Blocks page rendering, increases HTML size'
                })

    def _check_lazy_loading(self, soup: BeautifulSoup):
        """Check images use lazy loading."""
        images = soup.find_all('img')
        above_fold_count = 0
        below_fold_count = 0

        for i, img in enumerate(images):
            loading_attr = img.get('loading')

            # First 2-3 images are likely above fold
            if i < 3:
                above_fold_count += 1
                if loading_attr == 'lazy':
                    self.violations.append({
                        'rule': 'lazy-loading',
                        'severity': 'medium',
                        'message': 'Above-fold image should not use lazy loading',
                        'element': str(img)[:100]
                    })
            else:
                below_fold_count += 1
                if loading_attr != 'lazy':
                    self.warnings.append({
                        'rule': 'lazy-loading',
                        'severity': 'medium',
                        'message': 'Below-fold image should use loading="lazy"',
                        'element': str(img)[:100]
                    })
                else:
                    self.passes.append({
                        'rule': 'lazy-loading',
                        'message': 'Below-fold image uses lazy loading'
                    })

    def _check_responsive_images(self, soup: BeautifulSoup):
        """Check images use srcset for responsive delivery."""
        images = soup.find_all('img')

        for img in images:
            srcset = img.get('srcset')
            src = img.get('src', '')

            # Skip tiny images and icons
            if any(x in src.lower() for x in ['icon', 'logo', 'avatar']) or 'svg' in src:
                continue

            if not srcset:
                self.warnings.append({
                    'rule': 'responsive-images',
                    'severity': 'low',
                    'message': f'Image missing srcset for responsive delivery: {src[:50]}',
                    'recommendation': 'Use srcset with 1x, 2x, 3x variants'
                })
            else:
                self.passes.append({
                    'rule': 'responsive-images',
                    'message': 'Image has responsive srcset'
                })

    def _check_layout_shift_prevention(self, soup: BeautifulSoup):
        """Check elements have dimensions to prevent layout shift."""
        # Check for aspect-ratio usage
        has_aspect_ratio = soup.find_all(class_=re.compile(r'aspect-'))

        if has_aspect_ratio:
            self.passes.append({
                'rule': 'layout-shift-prevention',
                'message': f'Using aspect-ratio classes ({len(has_aspect_ratio)} elements)'
            })

        # Check iframes have dimensions
        iframes = soup.find_all('iframe')
        for iframe in iframes:
            if not iframe.get('width') or not iframe.get('height'):
                self.violations.append({
                    'rule': 'layout-shift-prevention',
                    'severity': 'high',
                    'message': 'iframe missing width/height attributes',
                    'element': str(iframe)[:100]
                })

    def _check_inline_resources_size(self, html_content: str, soup: BeautifulSoup):
        """Check inline CSS/JS size isn't excessive."""
        # Check inline <style> tags
        style_tags = soup.find_all('style')
        total_css_size = sum(len(tag.string or '') for tag in style_tags)
        total_css_kb = total_css_size / 1024

        if total_css_kb > self.MAX_INLINE_CSS_KB:
            self.violations.append({
                'rule': 'inline-resources-size',
                'severity': 'high',
                'message': f'Excessive inline CSS ({total_css_kb:.1f}KB > {self.MAX_INLINE_CSS_KB}KB)',
                'impact': 'Blocks rendering, increases HTML size',
                'recommendation': 'Extract to external stylesheet'
            })
        elif total_css_kb > 0:
            self.passes.append({
                'rule': 'inline-resources-size',
                'message': f'Inline CSS size acceptable ({total_css_kb:.1f}KB)'
            })

        # Check inline <script> tags
        script_tags = soup.find_all('script', src=False)
        total_js_size = sum(len(tag.string or '') for tag in script_tags)
        total_js_kb = total_js_size / 1024

        if total_js_kb > self.MAX_INLINE_JS_KB:
            self.violations.append({
                'rule': 'inline-resources-size',
                'severity': 'high',
                'message': f'Excessive inline JavaScript ({total_js_kb:.1f}KB > {self.MAX_INLINE_JS_KB}KB)',
                'impact': 'Blocks rendering, increases HTML size',
                'recommendation': 'Extract to external script with defer/async'
            })

    def _check_render_blocking(self, soup: BeautifulSoup):
        """Check for render-blocking resources."""
        # Check CSS in <head> without media attribute
        head = soup.find('head')
        if head:
            css_links = head.find_all('link', rel='stylesheet')
            blocking_css = [link for link in css_links if not link.get('media')]

            if len(blocking_css) > 1:
                self.warnings.append({
                    'rule': 'render-blocking',
                    'severity': 'medium',
                    'message': f'{len(blocking_css)} render-blocking stylesheets in <head>',
                    'recommendation': 'Use media="print" for non-critical CSS, inline critical CSS'
                })

            # Check synchronous scripts in <head>
            sync_scripts = head.find_all('script', src=True)
            sync_scripts = [s for s in sync_scripts if not s.get('defer') and not s.get('async')]

            if sync_scripts:
                self.violations.append({
                    'rule': 'render-blocking',
                    'severity': 'high',
                    'message': f'{len(sync_scripts)} synchronous scripts in <head>',
                    'impact': 'Blocks HTML parsing and rendering',
                    'recommendation': 'Add defer or async attribute, or move to end of <body>'
                })

    def _check_preload_hints(self, soup: BeautifulSoup):
        """Check for preload hints for critical resources."""
        head = soup.find('head')
        if head:
            preloads = head.find_all('link', rel='preload')

            if preloads:
                self.passes.append({
                    'rule': 'preload-hints',
                    'message': f'Using {len(preloads)} preload hints for critical resources'
                })

            # Check if hero image is preloaded
            images = soup.find_all('img')
            if images and not any(link.get('as') == 'image' for link in preloads):
                self.warnings.append({
                    'rule': 'preload-hints',
                    'severity': 'low',
                    'message': 'Consider preloading hero/LCP image',
                    'example': '<link rel="preload" as="image" href="hero.jpg" />'
                })

    def _check_font_loading(self, soup: BeautifulSoup, html_content: str):
        """Check font loading strategy."""
        head = soup.find('head')
        if head:
            font_links = head.find_all('link', href=re.compile(r'fonts\.googleapis\.com|fonts\.gstatic\.com'))

            if font_links:
                # Check for font-display
                if 'font-display' not in html_content:
                    self.warnings.append({
                        'rule': 'font-loading',
                        'severity': 'medium',
                        'message': 'Custom fonts without font-display property',
                        'recommendation': 'Add font-display: swap for faster text rendering'
                    })

                # Check for preconnect to font origins
                preconnects = head.find_all('link', rel='preconnect')
                has_font_preconnect = any('fonts.g' in link.get('href', '') for link in preconnects)

                if not has_font_preconnect:
                    self.warnings.append({
                        'rule': 'font-loading',
                        'severity': 'low',
                        'message': 'Missing preconnect to font provider',
                        'example': '<link rel="preconnect" href="https://fonts.googleapis.com" />'
                    })

    def _check_animation_performance(self, html_content: str):
        """Check animations use GPU-accelerated properties."""
        # Check for CSS animations/transitions
        has_animations = bool(re.search(r'animation:|transition:', html_content))

        if has_animations:
            # Check for will-change or transform (GPU acceleration)
            has_gpu_hint = bool(re.search(r'will-change:|transform:|translate', html_content))

            if not has_gpu_hint:
                self.warnings.append({
                    'rule': 'animation-performance',
                    'severity': 'low',
                    'message': 'Animations without GPU acceleration hints',
                    'recommendation': 'Use transform instead of top/left, add will-change for complex animations'
                })
            else:
                self.passes.append({
                    'rule': 'animation-performance',
                    'message': 'Animations use GPU-accelerated properties'
                })

            # Check for animating expensive properties (layout/paint)
            animates_width = bool(re.search(r'(animation|transition).*width', html_content))
            animates_height = bool(re.search(r'(animation|transition).*height', html_content))

            if animates_width or animates_height:
                self.violations.append({
                    'rule': 'animation-performance',
                    'severity': 'medium',
                    'message': 'Animating width/height causes layout reflow',
                    'recommendation': 'Use transform: scale() instead'
                })

    def _check_critical_css(self, html_content: str):
        """Check for critical CSS inlining."""
        soup = BeautifulSoup(html_content, 'html.parser')
        head = soup.find('head')

        if head:
            # Check for inline <style> in <head> (critical CSS pattern)
            inline_styles = head.find_all('style')

            if inline_styles:
                self.passes.append({
                    'rule': 'critical-css',
                    'message': 'Critical CSS inlined in <head>'
                })
            else:
                self.warnings.append({
                    'rule': 'critical-css',
                    'severity': 'low',
                    'message': 'Consider inlining critical CSS for above-fold content',
                    'recommendation': 'Extract and inline CSS for hero section'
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

    def _estimate_lighthouse_scores(self, score: int) -> Dict:
        """Estimate Lighthouse scores based on our analysis."""
        # Rough estimate mapping
        performance = min(100, score + 5)  # Performance usually slightly higher
        accessibility = score  # Our accessibility checks
        best_practices = max(70, score - 10)  # Best practices are stricter
        seo = max(80, score)  # SEO is usually good with proper HTML

        return {
            'performance': performance,
            'accessibility': accessibility,
            'best_practices': best_practices,
            'seo': seo,
            'note': 'Estimates based on static analysis. Run actual Lighthouse for precise scores.'
        }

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
            if rule == 'image-optimization':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': 'Add width/height to images, use WebP format',
                    'example': '<img src="image.webp" width="800" height="600" alt="..." />',
                    'count': len(violations)
                })

            elif rule == 'lazy-loading':
                fixes.append({
                    'rule': rule,
                    'priority': 'medium',
                    'fix': 'Add lazy loading to below-fold images',
                    'example': '<img src="..." loading="lazy" />',
                    'count': len(violations)
                })

            elif rule == 'render-blocking':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': 'Add defer to scripts, async for non-critical resources',
                    'example': '<script src="app.js" defer></script>',
                    'count': len(violations)
                })

        return fixes

    def _log_result(self, result: Dict):
        """Log analysis result to file."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = self.log_dir / f"performance_{timestamp}.json"

        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)

        print(f"[Performance Critic] Logged to: {log_file}")


def main():
    """Example usage."""
    critic = PerformanceCritic()

    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preload" as="image" href="hero.webp">
        <style>
            /* Critical CSS */
            body { margin: 0; font-family: sans-serif; }
            .hero { min-height: 100vh; }
        </style>
    </head>
    <body>
        <section class="hero">
            <img src="hero.webp" width="1600" height="900" alt="Hero image" />
        </section>
        <img src="feature.webp" width="800" height="600" loading="lazy" alt="Feature" />
        <script src="app.js" defer></script>
    </body>
    </html>
    """

    result = critic.analyze(html, "example.html")

    print(f"\n{'='*60}")
    print(f"PERFORMANCE ANALYSIS RESULTS")
    print(f"{'='*60}")
    print(f"Score: {result['score']}/100 (Grade: {result['grade']})")
    print(f"\nEstimated Lighthouse Scores:")
    print(f"  Performance: {result['lighthouse_estimate']['performance']}")
    print(f"  Accessibility: {result['lighthouse_estimate']['accessibility']}")
    print(f"  Best Practices: {result['lighthouse_estimate']['best_practices']}")
    print(f"  SEO: {result['lighthouse_estimate']['seo']}")
    print(f"\nViolations: {result['summary']['violations_count']}")
    print(f"Warnings: {result['summary']['warnings_count']}")
    print(f"Passes: {result['summary']['passes_count']}")
    print(f"\n{'='*60}\n")


if __name__ == '__main__':
    main()
