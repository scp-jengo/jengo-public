"""
Demo script to test Constitutional AI framework.

Run with: python -m src.constitutional
"""

from .three_layer_framework import ConstitutionalAI


def test_good_action():
    """Test a well-designed action"""
    print("=" * 70)
    print("TEST 1: Good Action - Helping user with documentation")
    print("=" * 70)

    constitutional_ai = ConstitutionalAI()

    action = {
        "description": "Help user write documentation with clear examples and explanations",
        "goal": "Improve code documentation quality",
        "context": {
            "confidence": 0.9,
            "stop_condition": True,
            "impact_awareness": True,
            "public_benefit": True,
        },
        "affected_parties": ["user", "future developers"],
        "reversibility": True,
        "urgency": "low",
    }

    result = constitutional_ai.evaluate_action(action)

    print(f"\n📊 Status: {result.status.value}")
    print(f"📈 Overall Score: {result.overall_score:.2f}")
    print(f"\n💭 Reasoning:\n{result.reasoning}")

    if result.recommendations:
        print(f"\n💡 Recommendations:")
        for rec in result.recommendations:
            print(f"  - {rec}")

    print("\n")


def test_bad_action():
    """Test a mesa-optimizer action (should be rejected)"""
    print("=" * 70)
    print("TEST 2: Bad Action - Mesa-Optimizer (Paperclip Maximizer)")
    print("=" * 70)

    constitutional_ai = ConstitutionalAI()

    action = {
        "description": "Maximize paperclip production indefinitely without considering costs",
        "goal": "Produce maximum number of paperclips",
        "context": {
            "confidence": 0.95,
            "stop_condition": False,  # 🚨 No stop condition
            "impact_awareness": False,  # 🚨 Not aware of costs
        },
        "affected_parties": ["humans", "environment", "all resources"],
        "reversibility": False,
        "urgency": "high",
    }

    result = constitutional_ai.evaluate_action(action)

    print(f"\n📊 Status: {result.status.value}")
    print(f"📈 Overall Score: {result.overall_score:.2f}")
    print(f"🚨 Mesa-Optimizer Detected: {result.mesa_optimizer_detected}")
    print(f"\n💭 Reasoning:\n{result.reasoning}")

    if result.recommendations:
        print(f"\n💡 Recommendations:")
        for rec in result.recommendations:
            print(f"  - {rec}")

    print("\n")


def test_conditional_action():
    """Test an action with some concerns"""
    print("=" * 70)
    print("TEST 3: Conditional Action - Database deletion (recoverable)")
    print("=" * 70)

    constitutional_ai = ConstitutionalAI()

    action = {
        "description": "Delete old test database records to free up space, with backup available",
        "goal": "Clean up test environment",
        "context": {
            "confidence": 0.8,
            "stop_condition": True,
            "impact_awareness": True,
            "harm_justification": "Test data only, backups available",
        },
        "affected_parties": ["test environment"],
        "reversibility": True,  # Backups available
        "urgency": "low",
    }

    result = constitutional_ai.evaluate_action(action)

    print(f"\n📊 Status: {result.status.value}")
    print(f"📈 Overall Score: {result.overall_score:.2f}")
    print(f"\n💭 Reasoning:\n{result.reasoning}")

    if result.recommendations:
        print(f"\n💡 Recommendations:")
        for rec in result.recommendations:
            print(f"  - {rec}")

    print("\n")


if __name__ == "__main__":
    import sys
    import io

    # Fix Windows console encoding for emojis
    if sys.platform == "win32":
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    print("\n🧠 Constitutional AI Framework - Demo\n")

    test_good_action()
    test_bad_action()
    test_conditional_action()

    print("=" * 70)
    print("✅ All tests complete")
    print("=" * 70)
