#!/usr/bin/env python3
"""Test the fixed image usage critic with Tailwind syntax."""

import sys
from pathlib import Path

# Add paths
sys.path.append(str(Path(__file__).parent / "critics"))

from orchestrator_wrapper import CriticOrchestrator

# Test HTML with Tailwind arbitrary value syntax
test_html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Test UI</title>
</head>
<body>
    <section class="hero bg-[url('https://images.unsplash.com/photo-1639322537228-f710d846310a')] bg-cover bg-center min-h-screen">
        <h1 class="text-6xl text-white">AI Platform</h1>
        <p class="text-xl text-gray-200">Next-generation technology</p>
    </section>

    <section class="features grid grid-cols-3 gap-6 p-12">
        <div class="feature-card bg-white rounded-xl p-6 shadow-lg">
            <img src="https://via.placeholder.com/400" alt="Feature 1" class="rounded-lg">
            <h3>Feature One</h3>
        </div>
        <div class="feature-card bg-white rounded-xl p-6 shadow-lg">
            <img src="https://via.placeholder.com/400" alt="Feature 2" class="rounded-lg">
            <h3>Feature Two</h3>
        </div>
        <div class="feature-card bg-white rounded-xl p-6 shadow-lg">
            <img src="https://via.placeholder.com/400" alt="Feature 3" class="rounded-lg">
            <h3>Feature Three</h3>
        </div>
    </section>
</body>
</html>"""

def main():
    print("\n" + "="*80)
    print("🧪 TESTING FIXED IMAGE USAGE CRITIC")
    print("="*80 + "\n")

    print("Test HTML includes:")
    print("  • Hero section with Tailwind bg-[url(...)] syntax")
    print("  • 3 feature images via <img> tags")
    print("  • Total: 4 images")
    print()

    # Run critic
    orchestrator = CriticOrchestrator()
    result = orchestrator.analyze(test_html, "tailwind-syntax-test")

    print("="*80)
    print("📊 RESULTS")
    print("="*80 + "\n")

    print(f"Overall Score: {result['overall_score']}/100 ({result['overall_grade']})")
    print(f"Production Ready: {result['production_ready']}\n")

    print("Individual Critic Scores:")
    for critic_name, score in result['critic_scores'].items():
        grade = result['critic_grades'].get(critic_name, 'N/A')
        print(f"  • {critic_name:20s}: {score:3d}/100 ({grade})")

    # Check image usage specifically
    image_score = result['critic_scores'].get('image_usage', 0)
    print(f"\n🎯 Image Usage Critic: {image_score}/100")

    if image_score >= 70:
        print("   ✅ SUCCESS - Tailwind syntax recognized!")
        print(f"   Expected improvement: ~{image_score - 28} points over previous")
    elif image_score >= 50:
        print("   ⚠️  PARTIAL - Some improvement but not full")
    else:
        print("   ❌ FAILED - Still not recognizing Tailwind syntax")

    print("\n" + "="*80 + "\n")

    return result

if __name__ == "__main__":
    result = main()
