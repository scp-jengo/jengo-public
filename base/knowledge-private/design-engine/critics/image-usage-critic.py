#!/usr/bin/env python3
"""
Image Usage Critic - Visual Content Analyzer

Part of the Infinite Improvement Architecture (Phase 1: Foundation)
Ensures EVERY UI uses images with superb gradients and alpha transparency.

Checks:
- Image presence (MANDATORY - no imageless UIs)
- Gradient overlay quality (alpha transparency 0.65-0.92)
- Glassmorphism implementation (backdrop-filter)
- Image sourcing strategy (Unsplash, local, user-provided)
- Hero section image backgrounds
- Texture usage in cards/features
- Avatar images in testimonials
- Proper background positioning
"""

import re
import json
from pathlib import Path
from typing import Dict, List
from datetime import datetime
from bs4 import BeautifulSoup


class ImageUsageCritic:
    """Automated critic for image usage and visual richness."""

    MIN_IMAGES_REQUIRED = 3  # Minimum images in any UI
    MIN_HERO_ALPHA = 0.65     # Minimum overlay opacity for hero
    MAX_HERO_ALPHA = 0.92     # Maximum overlay opacity for hero

    def __init__(self, log_dir: str = "C:/scripts/design-engine/critics/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.violations = []
        self.warnings = []
        self.passes = []

    def analyze(self, html_content: str, file_name: str = "generated-ui") -> Dict:
        """
        Analyze UI for proper image usage with gradients/alpha transparency.

        Returns:
            {
                'score': 0-100,
                'grade': 'A+' to 'F',
                'violations': [...],
                'warnings': [...],
                'passes': [...],
                'fixes': [...],
                'image_quality_score': 0-100
            }
        """
        self.violations = []
        self.warnings = []
        self.passes = []

        soup = BeautifulSoup(html_content, 'html.parser')

        # Run all checks
        self._check_image_presence(soup, html_content)
        self._check_hero_background_image(soup, html_content)
        self._check_gradient_overlays(html_content)
        self._check_glassmorphism(html_content)
        self._check_texture_backgrounds(html_content)
        self._check_avatar_images(soup)
        self._check_unsplash_usage(html_content)
        self._check_alpha_transparency_quality(html_content)
        self._check_background_positioning(html_content)
        self._check_blend_modes(html_content)

        # Calculate scores
        total_checks = len(self.violations) + len(self.warnings) + len(self.passes)
        violation_weight = 15  # Images are CRITICAL
        warning_weight = 4

        deductions = (len(self.violations) * violation_weight) + (len(self.warnings) * warning_weight)
        score = max(0, 100 - deductions)

        grade = self._calculate_grade(score)
        fixes = self._generate_fixes()
        image_quality_score = self._calculate_image_quality_score(html_content)

        result = {
            'file_name': file_name,
            'timestamp': datetime.now().isoformat(),
            'score': score,
            'grade': grade,
            'image_quality_score': image_quality_score,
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

    def _check_image_presence(self, soup: BeautifulSoup, html_content: str):
        """Check UI has sufficient images (MANDATORY)."""
        # Count actual <img> tags
        img_tags = soup.find_all('img')

        # Count background images in CSS
        bg_images = len(re.findall(r'background-image:\s*url\([^)]+\)', html_content))

        # Count Tailwind arbitrary value backgrounds: bg-[url('...')]
        tailwind_bg_images = len(re.findall(r'bg-\[url\([\'"].*?[\'"]?\)\]', html_content))

        total_images = len(img_tags) + bg_images + tailwind_bg_images

        if total_images == 0:
            self.violations.append({
                'rule': 'image-presence',
                'severity': 'critical',
                'message': 'NO IMAGES FOUND. Images are MANDATORY in modern UI design.',
                'impact': 'UI will look flat, unprofessional, incomplete'
            })
        elif total_images < self.MIN_IMAGES_REQUIRED:
            self.violations.append({
                'rule': 'image-presence',
                'severity': 'high',
                'message': f'Insufficient images ({total_images}). Minimum {self.MIN_IMAGES_REQUIRED} required.',
                'impact': 'UI lacks visual richness'
            })
        else:
            self.passes.append({
                'rule': 'image-presence',
                'message': f'Good image count: {total_images} images'
            })

    def _check_hero_background_image(self, soup: BeautifulSoup, html_content: str):
        """Check hero section has background image."""
        # Find hero section
        hero = soup.find(['section', 'div'], class_=re.compile(r'hero', re.I))

        if hero:
            # Check inline style for background-image
            style = hero.get('style', '')
            has_inline_bg = 'background-image' in style

            # Check class-based background (look in CSS)
            classes = ' '.join(hero.get('class', []))
            # Escape special regex characters in class names (e.g., Tailwind's bg-[url(...)])
            escaped_classes = re.escape(classes)
            has_css_bg = bool(re.search(rf'\.{escaped_classes}.*background-image', html_content))

            # Check Tailwind arbitrary value syntax: bg-[url('...')]
            has_tailwind_bg = bool(re.search(r'bg-\[url\([\'"].*?[\'"]?\)\]', classes))

            if not has_inline_bg and not has_css_bg and not has_tailwind_bg:
                self.violations.append({
                    'rule': 'hero-background-image',
                    'severity': 'critical',
                    'message': 'Hero section MUST have background image',
                    'example': 'background-image: url("https://images.unsplash.com/photo-...")'
                })
            else:
                self.passes.append({
                    'rule': 'hero-background-image',
                    'message': 'Hero has background image'
                })
        else:
            self.warnings.append({
                'rule': 'hero-background-image',
                'severity': 'medium',
                'message': 'No hero section detected'
            })

    def _check_gradient_overlays(self, html_content: str):
        """Check gradient overlays on images."""
        # Look for linear-gradient with rgba
        gradient_pattern = r'linear-gradient\([^)]*rgba\([^)]+\)'
        gradients = re.findall(gradient_pattern, html_content)

        if not gradients:
            self.violations.append({
                'rule': 'gradient-overlays',
                'severity': 'critical',
                'message': 'No gradient overlays found. MANDATORY for image backgrounds.',
                'example': 'background: linear-gradient(135deg, rgba(99, 102, 241, 0.85), rgba(168, 85, 247, 0.75))'
            })
        else:
            self.passes.append({
                'rule': 'gradient-overlays',
                'message': f'Gradient overlays present: {len(gradients)}'
            })

            # Check gradient direction (should be 135deg for modern look)
            has_135deg = any('135deg' in g for g in gradients)
            if not has_135deg:
                self.warnings.append({
                    'rule': 'gradient-overlays',
                    'severity': 'low',
                    'message': 'Consider using 135deg gradient direction for modern aesthetic'
                })

    def _check_glassmorphism(self, html_content: str):
        """Check for glassmorphism effects."""
        has_backdrop_filter = 'backdrop-filter' in html_content
        has_blur = 'blur(' in html_content

        if has_backdrop_filter and has_blur:
            self.passes.append({
                'rule': 'glassmorphism',
                'message': 'Glassmorphism effects present (backdrop-filter + blur)'
            })

            # Check for proper rgba background
            glass_rgba = re.findall(r'rgba\(\s*\d+,\s*\d+,\s*\d+,\s*0?\.\d+\)', html_content)
            if glass_rgba:
                self.passes.append({
                    'rule': 'glassmorphism',
                    'message': 'Proper glassmorphism rgba backgrounds'
                })
        else:
            self.warnings.append({
                'rule': 'glassmorphism',
                'severity': 'medium',
                'message': 'No glassmorphism detected. Consider adding backdrop-filter: blur(20px) with rgba backgrounds.'
            })

    def _check_texture_backgrounds(self, html_content: str):
        """Check for subtle texture backgrounds on cards."""
        # Look for low-opacity backgrounds
        subtle_opacity = re.findall(r'opacity:\s*0\.0[2-9]', html_content)

        if subtle_opacity:
            self.passes.append({
                'rule': 'texture-backgrounds',
                'message': 'Subtle texture backgrounds present'
            })
        else:
            self.warnings.append({
                'rule': 'texture-backgrounds',
                'severity': 'low',
                'message': 'Consider adding subtle image textures to cards (opacity: 0.03-0.06)'
            })

    def _check_avatar_images(self, soup: BeautifulSoup):
        """Check testimonials/team sections have avatar images."""
        # Look for testimonial sections
        testimonials = soup.find_all(['section', 'div'], class_=re.compile(r'testimonial|review|team', re.I))

        if testimonials:
            for section in testimonials:
                avatars = section.find_all('img', class_=re.compile(r'avatar|profile|photo', re.I))
                if not avatars:
                    avatars = section.find_all('img', src=re.compile(r'avatar|profile|portrait', re.I))

                if not avatars:
                    self.violations.append({
                        'rule': 'avatar-images',
                        'severity': 'medium',
                        'message': 'Testimonial/team section missing avatar images',
                        'example': '<img src="https://images.unsplash.com/photo-...portrait..." class="avatar" />'
                    })
                else:
                    self.passes.append({
                        'rule': 'avatar-images',
                        'message': f'Avatar images present: {len(avatars)}'
                    })

    def _check_unsplash_usage(self, html_content: str):
        """Check for Unsplash integration."""
        has_unsplash = 'unsplash.com' in html_content or 'source.unsplash.com' in html_content

        if has_unsplash:
            self.passes.append({
                'rule': 'unsplash-usage',
                'message': 'Using Unsplash for high-quality images'
            })
        else:
            self.warnings.append({
                'rule': 'unsplash-usage',
                'severity': 'low',
                'message': 'Not using Unsplash. Verify image quality from other sources.'
            })

    def _check_alpha_transparency_quality(self, html_content: str):
        """Check alpha transparency values are in correct ranges."""
        # Extract all rgba alpha values
        rgba_pattern = r'rgba\(\s*\d+,\s*\d+,\s*\d+,\s*(\d*\.?\d+)\)'
        alpha_values = [float(a) for a in re.findall(rgba_pattern, html_content)]

        if not alpha_values:
            self.violations.append({
                'rule': 'alpha-transparency-quality',
                'severity': 'high',
                'message': 'No rgba alpha transparency found. MANDATORY for gradient overlays.',
            })
            return

        # Check for proper overlay ranges
        # Hero overlays: 0.65-0.92 (strong)
        # Glassmorphism: 0.1-0.3 (see-through)
        # Textures: 0.02-0.06 (subtle)

        hero_alphas = [a for a in alpha_values if 0.65 <= a <= 0.92]
        glass_alphas = [a for a in alpha_values if 0.1 <= a <= 0.3]
        texture_alphas = [a for a in alpha_values if 0.02 <= a <= 0.06]

        if hero_alphas:
            self.passes.append({
                'rule': 'alpha-transparency-quality',
                'message': f'Hero-range alpha values present: {len(hero_alphas)}'
            })

        if glass_alphas:
            self.passes.append({
                'rule': 'alpha-transparency-quality',
                'message': f'Glassmorphism-range alpha values: {len(glass_alphas)}'
            })

        # Check for alpha = 1.0 (fully opaque overlays - anti-pattern)
        opaque_overlays = alpha_values.count(1.0)
        if opaque_overlays > 0:
            self.violations.append({
                'rule': 'alpha-transparency-quality',
                'severity': 'high',
                'message': f'{opaque_overlays} fully opaque overlays (alpha=1.0). Images hidden!',
                'fix': 'Reduce to 0.75-0.92 for overlays to show image through'
            })

    def _check_background_positioning(self, html_content: str):
        """Check background positioning for parallax/fixed effects."""
        has_fixed = 'background-attachment: fixed' in html_content or 'background-attachment:fixed' in html_content
        has_cover = 'background-size: cover' in html_content or 'background-size:cover' in html_content
        has_center = 'background-position: center' in html_content or 'background-position:center' in html_content

        if has_fixed:
            self.passes.append({
                'rule': 'background-positioning',
                'message': 'Parallax effect (background-attachment: fixed)'
            })

        if has_cover and has_center:
            self.passes.append({
                'rule': 'background-positioning',
                'message': 'Proper background sizing (cover + center)'
            })
        elif has_cover or has_center:
            self.warnings.append({
                'rule': 'background-positioning',
                'severity': 'low',
                'message': 'Incomplete background positioning. Use: cover + center + fixed'
            })

    def _check_blend_modes(self, html_content: str):
        """Check for CSS blend modes."""
        has_blend_mode = 'background-blend-mode' in html_content or 'mix-blend-mode' in html_content

        if has_blend_mode:
            self.passes.append({
                'rule': 'blend-modes',
                'message': 'Using CSS blend modes for advanced effects'
            })
        else:
            self.warnings.append({
                'rule': 'blend-modes',
                'severity': 'low',
                'message': 'Consider background-blend-mode: overlay for texture patterns'
            })

    def _calculate_image_quality_score(self, html_content: str) -> int:
        """Calculate overall image quality score (0-100)."""
        score = 100

        # Presence check (most critical)
        img_count = len(re.findall(r'<img|background-image|bg-\[url\(', html_content))
        if img_count == 0:
            score -= 50
        elif img_count < 3:
            score -= 25

        # Gradient overlay check
        if 'linear-gradient' not in html_content:
            score -= 30

        # Alpha transparency check
        if 'rgba(' not in html_content:
            score -= 20

        # Glassmorphism bonus
        if 'backdrop-filter' in html_content:
            score += 10

        # Parallax bonus
        if 'background-attachment: fixed' in html_content:
            score += 5

        # Unsplash bonus
        if 'unsplash.com' in html_content:
            score += 5

        return max(0, min(100, score))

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
            if rule == 'image-presence':
                fixes.append({
                    'rule': rule,
                    'priority': 'critical',
                    'fix': 'Add images throughout UI - hero background, feature cards, testimonials',
                    'example': 'background-image: url("https://images.unsplash.com/photo-1639322537228-f710d846310a")',
                    'count': len(violations)
                })

            elif rule == 'gradient-overlays':
                fixes.append({
                    'rule': rule,
                    'priority': 'critical',
                    'fix': 'Add gradient overlays to all image backgrounds',
                    'example': 'linear-gradient(135deg, rgba(99,102,241,0.85) 0%, rgba(168,85,247,0.75) 100%)',
                    'count': len(violations)
                })

            elif rule == 'alpha-transparency-quality':
                fixes.append({
                    'rule': rule,
                    'priority': 'high',
                    'fix': 'Adjust alpha transparency to proper ranges',
                    'example': 'Hero overlays: 0.75-0.92, Glassmorphism: 0.15-0.3, Textures: 0.03-0.06',
                    'count': len(violations)
                })

        return fixes

    def _log_result(self, result: Dict):
        """Log analysis result to file."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = self.log_dir / f"image_usage_{timestamp}.json"

        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)

        print(f"[Image Usage Critic] Logged to: {log_file}")


def main():
    """Example usage."""
    critic = ImageUsageCritic()

    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <style>
            .hero {
                background-image: url('https://images.unsplash.com/photo-1639322537228-f710d846310a');
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
                position: relative;
            }
            .hero::before {
                content: '';
                position: absolute;
                inset: 0;
                background: linear-gradient(135deg,
                    rgba(99, 102, 241, 0.88) 0%,
                    rgba(168, 85, 247, 0.75) 100%
                );
                backdrop-filter: blur(2px);
            }
            .glass-card {
                background: rgba(255, 255, 255, 0.15);
                backdrop-filter: blur(20px) saturate(180%);
            }
            .feature-card::after {
                background-image: url('texture.jpg');
                opacity: 0.05;
            }
        </style>
    </head>
    <body>
        <section class="hero">
            <h1>Beautiful UI</h1>
        </section>
        <div class="glass-card">Glassmorphism</div>
        <div class="testimonial">
            <img src="https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d" alt="User" />
        </div>
    </body>
    </html>
    """

    result = critic.analyze(html, "example.html")

    print(f"\n{'='*60}")
    print(f"IMAGE USAGE ANALYSIS RESULTS")
    print(f"{'='*60}")
    print(f"Score: {result['score']}/100 (Grade: {result['grade']})")
    print(f"Image Quality Score: {result['image_quality_score']}/100")
    print(f"\nViolations: {result['summary']['violations_count']}")
    print(f"Warnings: {result['summary']['warnings_count']}")
    print(f"Passes: {result['summary']['passes_count']}")

    if result['violations']:
        print(f"\n{'─'*60}")
        print("VIOLATIONS:")
        for v in result['violations']:
            print(f"  • [{v['severity'].upper()}] {v['message']}")

    print(f"\n{'='*60}\n")


if __name__ == '__main__':
    main()
