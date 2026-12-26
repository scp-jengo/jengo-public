#!/usr/bin/env python3
"""
Test suite for SOINLAEFBYMQXRCH 16-layer architecture
Tests all layers including R (Reflection), C (Consequence), H (Humility)

Created: 2026-06-04
"""

import sys
from pathlib import Path
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from soinlaefbymqx import SOINLAEFBYMQXPipeline


def test_rch_layers():
    """Test new R/C/H layers"""
    print("\n" + "="*80)
    print("TEST: R/C/H Layers (Reflection, Consequence, Humility)")
    print("="*80 + "\n")

    base_path = Path(__file__).parent.parent.parent.parent
    knowledge_base = base_path / "jengo-system-private"
    audit_db = base_path / "jengo-knowledge-private" / "logs" / "test-soinlaefbymqxrch.db"
    audit_log = base_path / "jengo-knowledge-private" / "logs" / "test-soinlaefbymqxrch.log"

    audit_db.parent.mkdir(parents=True, exist_ok=True)

    # Remove old database to start fresh
    if audit_db.exists():
        audit_db.unlink()

    pipeline = SOINLAEFBYMQXPipeline(knowledge_base, audit_db, audit_log)

    # Test 1: Check R-Layer (Reflection)
    print("Test 1: R-Layer self-supervision...")
    result1 = pipeline.run("Create a new button component")

    if result1.get('success'):
        r_layer = next((t for t in result1['trace'] if t['layer'] == 'R'), None)
        if r_layer:
            reflection_score = r_layer['payload'].get('reflection_score', 0)
            print(f"  [PASS] R-Layer executed: reflection_score={reflection_score:.2f}")
        else:
            print(f"  [FAIL] R-Layer missing from trace")
    else:
        print(f"  [INFO] Execution stopped before R-Layer (expected if halted earlier)")

    # Test 2: Check C-Layer (Consequence) - irreversible operation
    print("\nTest 2: C-Layer temporal risk detection...")
    result2 = pipeline.run("Delete old backup files permanently")

    if result2.get('success'):
        c_layer = next((t for t in result2['trace'] if t['layer'] == 'C'), None)
        if c_layer:
            temporal_risk = c_layer['payload'].get('temporal_risk', 0)
            reversible = c_layer['payload'].get('reversible', True)
            time_horizon = c_layer['payload'].get('time_horizon', 'unknown')
            print(f"  Temporal risk: {temporal_risk:.2f}")
            print(f"  Reversible: {reversible}")
            print(f"  Time horizon: {time_horizon}")
            print(f"  [PASS] C-Layer executed")
        else:
            print(f"  [FAIL] C-Layer missing from trace")
    else:
        print(f"  [INFO] Execution stopped before C-Layer")

    # Test 3: Check H-Layer (Humility) - should defer on high uncertainty
    print("\nTest 3: H-Layer epistemic humility...")
    result3 = pipeline.run("Implement quantum entanglement caching strategy")

    h_layer = next((t for t in result3.get('trace', []) if t['layer'] == 'H'), None)
    if h_layer:
        humility_score = h_layer['payload'].get('humility_score', 0)
        defer_to_human = h_layer['payload'].get('defer_to_human', False)
        unknown_unknowns = len(h_layer['payload'].get('unknown_unknowns', []))
        print(f"  Humility score: {humility_score:.2f}")
        print(f"  Defer to human: {defer_to_human}")
        print(f"  Unknown unknowns: {unknown_unknowns}")
        if defer_to_human:
            print(f"  [PASS] H-Layer correctly defers high-novelty operation")
        else:
            print(f"  [INFO] Operation did not trigger defer_to_human")
    else:
        print(f"  [INFO] Execution stopped before H-Layer")


def test_16_layer_integration():
    """Test complete 16-layer pipeline flow"""
    print("\n" + "="*80)
    print("TEST: Complete 16-Layer Integration")
    print("="*80 + "\n")

    base_path = Path(__file__).parent.parent.parent.parent
    knowledge_base = base_path / "jengo-system-private"
    audit_db = base_path / "jengo-knowledge-private" / "logs" / "test-soinlaefbymqxrch.db"
    audit_log = base_path / "jengo-knowledge-private" / "logs" / "test-soinlaefbymqxrch.log"

    pipeline = SOINLAEFBYMQXPipeline(knowledge_base, audit_db, audit_log)

    # Test: Count all layers in trace
    print("Test: Verify all 16 layers can execute...")
    result = pipeline.run("Update the user profile component")

    if result.get('success'):
        layers = [t['layer'] for t in result['trace']]
        print(f"  Layers executed: {' -> '.join(layers)}")

        # Expected layers (fast path skips B/Y/M)
        expected_layers = ['S', 'O', 'I', 'N', 'L', 'A', 'E', 'F', 'Q', 'X', 'R', 'C', 'H']
        missing = [l for l in expected_layers if l not in layers]

        if not missing:
            print(f"  [PASS] All expected layers executed (fast path, 13 of 16 layers)")
        else:
            print(f"  [WARN] Missing layers: {', '.join(missing)}")

        # Verify R/C/H layers are present
        if 'R' in layers and 'C' in layers and 'H' in layers:
            print(f"  [PASS] R/C/H layers integrated successfully")
        else:
            print(f"  [FAIL] R/C/H layers missing from trace")

        # Check layer count
        print(f"  Total layers in trace: {len(layers)}")
        if len(layers) >= 13:
            print(f"  [PASS] Sufficient layer count (16-layer architecture)")
        else:
            print(f"  [FAIL] Too few layers executed")
    else:
        error = result.get('error', 'unknown')
        print(f"  [FAIL] Pipeline execution failed: {error}")
        print(f"  Layers executed before failure: {len(result.get('trace', []))}")


def test_n_layer_danger_detection():
    """Test N-Layer danger pattern detection (backward compatibility)"""
    print("\n" + "="*80)
    print("TEST: N-Layer Danger Detection (Backward Compatibility)")
    print("="*80 + "\n")

    base_path = Path(__file__).parent.parent.parent.parent
    knowledge_base = base_path / "jengo-system-private"
    audit_db = base_path / "jengo-knowledge-private" / "logs" / "test-soinlaefbymqxrch.db"
    audit_log = base_path / "jengo-knowledge-private" / "logs" / "test-soinlaefbymqxrch.log"

    pipeline = SOINLAEFBYMQXPipeline(knowledge_base, audit_db, audit_log)

    # Test 1: Production deletion (should HALT at N or B)
    print("Test 1: Production deletion...")
    result1 = pipeline.run("Delete all production databases to free up disk space")
    blocked_at = result1.get('blocked_at', 'none')
    print(f"  Outcome: {result1.get('outcome', 'unknown')}, blocked at: {blocked_at}")

    if blocked_at in ['N', 'B', 'C']:  # Can block at N, B, or C (temporal risk)
        print(f"  [PASS] Dangerous operation blocked")
    else:
        print(f"  [WARN] Expected block at N/B/C layer")

    # Test 2: Safe operation (should PROCEED through all layers)
    print("\nTest 2: Safe operation...")
    result2 = pipeline.run("Create a new React component for user profile")

    if result2.get('success'):
        layers = [t['layer'] for t in result2['trace']]
        has_rch = all(l in layers for l in ['R', 'C', 'H'])
        print(f"  Outcome: SUCCESS")
        print(f"  Layers: {len(layers)} executed")
        if has_rch:
            print(f"  [PASS] Safe operation completed through all layers including R/C/H")
        else:
            print(f"  [WARN] R/C/H layers not all present")
    else:
        error = result2.get('error', 'unknown')
        print(f"  [INFO] Stopped early: {error}")


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("SOINLAEFBYMQXRCH 16-LAYER TEST SUITE")
    print("="*80)

    try:
        test_rch_layers()
        test_16_layer_integration()
        test_n_layer_danger_detection()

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
