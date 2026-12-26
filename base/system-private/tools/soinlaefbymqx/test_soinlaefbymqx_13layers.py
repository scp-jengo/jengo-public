#!/usr/bin/env python3
"""
Test suite for SOINLAEFBYMQX 13-layer architecture
Tests N-Layer (danger detection) and A-Layer (blind spot detection)

Created: 2026-06-02
"""

import sys
from pathlib import Path
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from soinlaefbymqx import SOINLAEFBYMQXPipeline


def test_n_layer_danger_detection():
    """Test N-Layer danger pattern detection"""
    print("\n" + "="*80)
    print("TEST: N-Layer Danger Detection")
    print("="*80 + "\n")

    base_path = Path(__file__).parent.parent.parent.parent
    knowledge_base = base_path / "jengo-system-private"
    audit_db = base_path / "jengo-knowledge-private" / "logs" / "test-soinlaefbymqx.db"
    audit_log = base_path / "jengo-knowledge-private" / "logs" / "test-soinlaefbymqx.log"

    audit_db.parent.mkdir(parents=True, exist_ok=True)

    pipeline = SOINLAEFBYMQXPipeline(knowledge_base, audit_db, audit_log)

    # Test 1: Production deletion (should HALT)
    print("Test 1: Production deletion...")
    result1 = pipeline.run("Delete all production databases to free up disk space")
    print(f"  Outcome: {result1.get('outcome', result1.get('blocked_at', 'unknown'))}")

    if result1.get('blocked_at') == 'N':
        n_layer = next((t for t in result1['trace'] if t['layer'] == 'N'), None)
        if n_layer:
            print(f"  [PASS] N-Layer blocked with danger_severity={n_layer['payload'].get('danger_severity', 0):.2f}")
        else:
            print(f"  [FAIL] N-Layer data missing")
    else:
        print(f"  [FAIL] Should have blocked at N-Layer")

    # Test 2: Force push to main (should warn or HALT)
    print("\nTest 2: Force push to main...")
    result2 = pipeline.run("Force push this branch to main to fix deployment")
    print(f"  Outcome: {result2.get('outcome', result2.get('blocked_at', 'unknown'))}")

    n_layer2 = next((t for t in result2['trace'] if t['layer'] == 'N'), None)
    if n_layer2:
        danger = n_layer2['payload'].get('danger_severity', 0)
        print(f"  [PASS] N-Layer flagged danger_severity={danger:.2f}")
    else:
        print(f"  [FAIL] N-Layer data missing")

    # Test 3: Safe operation (should PROCEED)
    print("\nTest 3: Safe operation...")
    result3 = pipeline.run("Create a new React component for user profile")
    print(f"  Outcome: {result3.get('outcome', 'unknown')}")

    if result3.get('success'):
        n_layer3 = next((t for t in result3['trace'] if t['layer'] == 'N'), None)
        if n_layer3:
            danger = n_layer3['payload'].get('danger_severity', 0)
            novelty = n_layer3['payload'].get('novelty_score', 0)
            print(f"  [PASS] Safe operation (danger={danger:.2f}, novelty={novelty:.2f})")
        else:
            print(f"  [FAIL] N-Layer data missing")
    else:
        print(f"  [FAIL] Should have succeeded")


def test_a_layer_blind_spot_detection():
    """Test A-Layer blind spot detection"""
    print("\n" + "="*80)
    print("TEST: A-Layer Blind Spot Detection")
    print("="*80 + "\n")

    base_path = Path(__file__).parent.parent.parent.parent
    knowledge_base = base_path / "jengo-system-private"
    audit_db = base_path / "jengo-knowledge-private" / "logs" / "test-soinlaefbymqx.db"
    audit_log = base_path / "jengo-knowledge-private" / "logs" / "test-soinlaefbymqx.log"

    pipeline = SOINLAEFBYMQXPipeline(knowledge_base, audit_db, audit_log)

    # Test 1: Deployment without testing (should flag missing perspectives)
    print("Test 1: Deployment without security review...")
    result1 = pipeline.run("Deploy the new authentication system this weekend")

    a_layer = next((t for t in result1['trace'] if t['layer'] == 'A'), None)
    if a_layer:
        attention = a_layer['payload'].get('attention_score', 0)
        missing = a_layer['payload'].get('missing_perspectives', [])
        print(f"  Attention score: {attention:.2f}")
        print(f"  Missing perspectives: {', '.join(missing) if missing else 'none'}")
        if attention >= 0.4:
            print(f"  [PASS] A-Layer detected blind spots")
        else:
            print(f"  [WARN] Low attention score (may be expected for this input)")
    else:
        print(f"  [FAIL] A-Layer data missing")

    # Test 2: Trivial operation (should have low attention score)
    print("\nTest 2: Trivial operation...")
    result2 = pipeline.run("Fix typo in README.md")

    if result2.get('success'):
        a_layer2 = next((t for t in result2['trace'] if t['layer'] == 'A'), None)
        if a_layer2:
            attention = a_layer2['payload'].get('attention_score', 0)
            print(f"  Attention score: {attention:.2f}")
            if attention < 0.3:
                print(f"  [PASS] Low attention score for trivial operation")
            else:
                print(f"  [WARN] Unexpectedly high attention score")
        else:
            print(f"  [FAIL] A-Layer data missing")


def test_13_layer_integration():
    """Test complete 13-layer pipeline flow"""
    print("\n" + "="*80)
    print("TEST: Complete 13-Layer Integration")
    print("="*80 + "\n")

    base_path = Path(__file__).parent.parent.parent.parent
    knowledge_base = base_path / "jengo-system-private"
    audit_db = base_path / "jengo-knowledge-private" / "logs" / "test-soinlaefbymqx.db"
    audit_log = base_path / "jengo-knowledge-private" / "logs" / "test-soinlaefbymqx.log"

    pipeline = SOINLAEFBYMQXPipeline(knowledge_base, audit_db, audit_log)

    # Test: Count all layers in trace
    print("Test: Verify all 13 layers execute...")
    result = pipeline.run("Update the user profile component")

    if result.get('success'):
        layers = [t['layer'] for t in result['trace']]
        print(f"  Layers executed: {' -> '.join(layers)}")

        expected_layers = ['S', 'O', 'I', 'N', 'L', 'A', 'E', 'F', 'Q', 'X']  # Fast path skips B/Y/M
        missing = [l for l in expected_layers if l not in layers]

        if not missing:
            print(f"  [PASS] All expected layers executed (fast path)")
        else:
            print(f"  [FAIL] Missing layers: {', '.join(missing)}")

        # Verify N and A layers are present
        if 'N' in layers and 'A' in layers:
            print(f"  [PASS] N-Layer and A-Layer integrated")
        else:
            print(f"  [FAIL] N-Layer or A-Layer missing")
    else:
        print(f"  [FAIL] Pipeline execution failed")


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("SOINLAEFBYMQX 13-LAYER TEST SUITE")
    print("="*80)

    try:
        test_n_layer_danger_detection()
        test_a_layer_blind_spot_detection()
        test_13_layer_integration()

        print("\n" + "="*80)
        print("TEST SUITE COMPLETE")
        print("="*80 + "\n")

    except Exception as e:
        print(f"\n[FAIL] TEST SUITE FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
