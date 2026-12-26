#!/usr/bin/env python3
"""
Full 50-Generation Test for Beautiful UI V4 Infinite Mode

This will take approximately 15-20 minutes to complete.
Expected result: 90-95/100 quality (A- to A grade)
"""

import sys
from pathlib import Path

# Add paths
design_engine_dir = Path(__file__).parent
sys.path.append(str(design_engine_dir))

from beautiful_ui_v4_infinite import BeautifulUIV4

def main():
    """Run full 50-generation infinite improvement test."""

    print(f"\n{'='*80}")
    print(f"🚀 BEAUTIFUL UI V4 - FULL 50-GENERATION TEST")
    print(f"{'='*80}\n")
    print(f"Expected Quality: 90-95/100 (A- to A)")
    print(f"Expected Time: 15-20 minutes")
    print(f"Generations: 50")
    print(f"Population per generation: 5")
    print(f"\n{'='*80}\n")

    # Initialize generator
    generator = BeautifulUIV4()

    # Run infinite mode with full 50 generations
    result = generator.generate(
        description="Dark theme landing page for AI platform",
        mode="infinite",
        generations=50,
        population_size=5
    )

    # Print results
    print(f"\n{'='*80}")
    print(f"🎉 50-GENERATION TEST COMPLETE")
    print(f"{'='*80}\n")
    print(f"📊 Final Results:")
    print(f"   Score: {result['score']}/100")
    print(f"   Grade: {result['grade']}")
    print(f"   Production Ready: {result['production_ready']}")
    print(f"   Best Generation: #{result['best_generation']}")
    print(f"\n📈 Comparison to Predictions:")
    print(f"   Expected: 90-95/100 (A- to A)")
    print(f"   Actual: {result['score']}/100 ({result['grade']})")

    if result['score'] >= 90:
        print(f"\n✅ PREDICTION CONFIRMED - Reached A-grade quality!")
    elif result['score'] >= 87:
        print(f"\n⚠️  Close to prediction - Good quality achieved")
    else:
        print(f"\n❌ Below prediction - May need more generations or tuning")

    print(f"\n📊 Evolution History:")
    for i, entry in enumerate(result['history'][-10:], 1):  # Last 10 generations
        gen = entry['generation']
        best = entry['global_best']
        print(f"   Gen {gen:2d}: {best}/100")

    print(f"\n{'='*80}\n")

    return result


if __name__ == "__main__":
    result = main()
