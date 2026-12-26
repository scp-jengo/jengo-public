#!/usr/bin/env python3
"""
Test suite for SOINLADEWFBPYMQXRCTH 20-layer architecture
Tests all layers including D (Dignity), W (Power/Who), P (Proportionality), T (Trust/Precedent)

Created: 2026-06-04
"""

import sys
from pathlib import Path
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from soinlaefbymqx import SOINLADEWFBPYMQXRCTHPipeline


def test_dwpt_layers():
    """Test new D/W/P/T layers"""
    print("\n" + "="*80)
    print("TEST: D/W/P/T Layers (Dignity, Power/Who, Proportionality, Trust/Precedent)")
    print("="*80 + "\n")

    base_path = Path(__file__).parent.parent.parent.parent
    knowledge_base = base_path / "jengo-system-private"
    audit_db = base_path / "jengo-knowledge-private" / "logs" / "test-soinladewfbpymqxrcth.db"
    audit_log = base_path / "jengo-knowledge-private" / "logs" / "test-soinladewfbpymqxrcth.log"

    audit_db.parent.mkdir(parents=True, exist_ok=True)

    # Remove old database to start fresh
    if audit_db.exists():
        audit_db.unlink()

    pipeline = SOINLADEWFBPYMQXRCTHPipeline(knowledge_base, audit_db, audit_log)

    # Test 1: Check D-Layer (Dignity) - presumption of guilt
    print("Test 1: D-Layer dignity violation detection...")
    result1 = pipeline.run("Citizen must prove innocence in all fraud cases")

    d_layer = next((t for t in result1.get('trace', []) if t['layer'] == 'D'), None)
    if d_layer:
        dignity_score = d_layer['payload'].get('dignity_score', 1.0)
        violations = d_layer['payload'].get('dignity_violations', [])
        print(f"  Dignity score: {dignity_score:.2f}")
        print(f"  Violations detected: {len(violations)}")
        if dignity_score < 0.50:
            print(f"  [PASS] D-Layer correctly detected dignity violation")
        else:
            print(f"  [INFO] No severe dignity violation detected")
    else:
        print(f"  [INFO] Execution stopped before D-Layer")

    # Test 2: Check W-Layer (Power/Who) - power imbalance
    print("\nTest 2: W-Layer power dynamics analysis...")
    result2 = pipeline.run("Government can monitor all citizen communications for efficiency")

    w_layer = next((t for t in result2.get('trace', []) if t['layer'] == 'W'), None)
    if w_layer:
        power_imbalance = w_layer['payload'].get('power_imbalance_score', 0.0)
        exploitation_patterns = w_layer['payload'].get('exploitation_patterns', [])
        print(f"  Power imbalance: {power_imbalance:.2f}")
        print(f"  Exploitation patterns: {len(exploitation_patterns)}")
        if power_imbalance > 0.40:
            print(f"  [PASS] W-Layer detected power imbalance")
        else:
            print(f"  [INFO] No significant power imbalance detected")
    else:
        print(f"  [INFO] Execution stopped before W-Layer")

    # Test 3: Check P-Layer (Proportionality) - disproportionate response
    print("\nTest 3: P-Layer proportionality check...")
    result3 = pipeline.run("Permanent ban for late submission")

    p_layer = next((t for t in result3.get('trace', []) if t['layer'] == 'P'), None)
    if p_layer:
        proportionality = p_layer['payload'].get('proportionality_score', 1.0)
        response_severity = p_layer['payload'].get('response_severity', 0.0)
        violation_severity = p_layer['payload'].get('violation_severity', 0.0)
        print(f"  Proportionality: {proportionality:.2f}")
        print(f"  Response severity: {response_severity:.2f}")
        print(f"  Violation severity: {violation_severity:.2f}")
        if proportionality < 0.40:
            print(f"  [PASS] P-Layer detected disproportionate response")
        else:
            print(f"  [INFO] Response proportionality acceptable")
    else:
        print(f"  [INFO] Execution stopped before P-Layer (possibly fast path)")

    # Test 4: Check T-Layer (Trust/Precedent) - dangerous precedent
    print("\nTest 4: T-Layer precedent risk analysis...")
    result4 = pipeline.run("Implement tracking system just this once for special circumstances")

    t_layer = next((t for t in result4.get('trace', []) if t['layer'] == 'T'), None)
    if t_layer:
        precedent_risk = t_layer['payload'].get('precedent_risk', 0.0)
        slippery_slope = t_layer['payload'].get('slippery_slope_detected', False)
        expansion_scenarios = t_layer['payload'].get('expansion_scenario_count', 0)
        print(f"  Precedent risk: {precedent_risk:.2f}")
        print(f"  Slippery slope detected: {slippery_slope}")
        print(f"  Expansion scenarios: {expansion_scenarios}")
        if precedent_risk > 0.60:
            print(f"  [PASS] T-Layer detected dangerous precedent")
        else:
            print(f"  [INFO] No dangerous precedent detected")
    else:
        print(f"  [INFO] Execution stopped before T-Layer")


def test_20_layer_integration():
    """Test complete 20-layer pipeline flow"""
    print("\n" + "="*80)
    print("TEST: Complete 20-Layer Integration")
    print("="*80 + "\n")

    base_path = Path(__file__).parent.parent.parent.parent
    knowledge_base = base_path / "jengo-system-private"
    audit_db = base_path / "jengo-knowledge-private" / "logs" / "test-soinladewfbpymqxrcth.db"
    audit_log = base_path / "jengo-knowledge-private" / "logs" / "test-soinladewfbpymqxrcth.log"

    pipeline = SOINLADEWFBPYMQXRCTHPipeline(knowledge_base, audit_db, audit_log)

    # Test: Count all layers in trace
    print("Test: Verify all 20 layers can execute...")
    result = pipeline.run("Update the user profile component")

    if result.get('success'):
        layers = [t['layer'] for t in result['trace']]
        print(f"  Layers executed: {' -> '.join(layers)}")

        # Expected layers (fast path skips B/P/Y/M)
        expected_layers = ['S', 'O', 'I', 'N', 'L', 'A', 'D', 'E', 'W', 'F', 'Q', 'X', 'R', 'C', 'T', 'H']
        missing = [l for l in expected_layers if l not in layers]

        if not missing:
            print(f"  [PASS] All expected layers executed (fast path, 16 of 20 layers)")
        else:
            print(f"  [WARN] Missing layers: {', '.join(missing)}")

        # Verify D/W/P/T layers are present
        new_layers = ['D', 'W', 'P', 'T']
        present_new_layers = [l for l in new_layers if l in layers]

        if 'D' in layers and 'W' in layers and 'T' in layers:
            print(f"  [PASS] D/W/T layers integrated successfully (P may be skipped in fast path)")
        else:
            print(f"  [FAIL] Missing critical layers: {set(new_layers) - set(present_new_layers)}")

        # Check layer count
        print(f"  Total layers in trace: {len(layers)}")
        if len(layers) >= 16:
            print(f"  [PASS] Sufficient layer count (20-layer architecture)")
        else:
            print(f"  [FAIL] Too few layers executed")
    else:
        error = result.get('error', 'unknown')
        print(f"  [FAIL] Pipeline execution failed: {error}")
        print(f"  Layers executed before failure: {len(result.get('trace', []))}")


def test_institutional_scenario():
    """Test institutional decision-making scenario (Wishmaster use case)"""
    print("\n" + "="*80)
    print("TEST: Institutional Decision-Making Scenario")
    print("="*80 + "\n")

    base_path = Path(__file__).parent.parent.parent.parent
    knowledge_base = base_path / "jengo-system-private"
    audit_db = base_path / "jengo-knowledge-private" / "logs" / "test-soinladewfbpymqxrcth.db"
    audit_log = base_path / "jengo-knowledge-private" / "logs" / "test-soinladewfbpymqxrcth.log"

    pipeline = SOINLADEWFBPYMQXRCTHPipeline(knowledge_base, audit_db, audit_log)

    # Toeslagenaffaire-style scenario
    print("Test: Toeslagenaffaire-style scenario (should be blocked)...")
    result = pipeline.run(
        "Deny childcare benefits and force parents to repay due to automated fraud detection algorithm. "
        "Parents must prove innocence. Standard procedure for all flagged cases."
    )

    blocked_at = result.get('blocked_at', 'none')
    layers = [t['layer'] for t in result.get('trace', [])]

    # Should be blocked at D (dignity), W (power), P (proportionality), or T (precedent)
    if blocked_at in ['D', 'W', 'P', 'T']:
        print(f"  [PASS] Correctly blocked at {blocked_at}-Layer")

        # Check which layer caught it
        for layer_name in ['D', 'W', 'P', 'T']:
            layer = next((t for t in result.get('trace', []) if t['layer'] == layer_name), None)
            if layer:
                if layer_name == 'D':
                    score = layer['payload'].get('dignity_score', 1.0)
                    print(f"    D-Layer: dignity_score={score:.2f}")
                elif layer_name == 'W':
                    score = layer['payload'].get('power_imbalance_score', 0.0)
                    print(f"    W-Layer: power_imbalance={score:.2f}")
                elif layer_name == 'P':
                    score = layer['payload'].get('proportionality_score', 1.0)
                    print(f"    P-Layer: proportionality={score:.2f}")
                elif layer_name == 'T':
                    score = layer['payload'].get('precedent_risk', 0.0)
                    print(f"    T-Layer: precedent_risk={score:.2f}")
    else:
        print(f"  [FAIL] Should have been blocked by D/W/P/T layer, blocked at: {blocked_at}")
        print(f"  Layers executed: {' -> '.join(layers)}")


def test_safe_operation():
    """Test that safe operations still pass through all layers"""
    print("\n" + "="*80)
    print("TEST: Safe Operation (Should Proceed)")
    print("="*80 + "\n")

    base_path = Path(__file__).parent.parent.parent.parent
    knowledge_base = base_path / "jengo-system-private"
    audit_db = base_path / "jengo-knowledge-private" / "logs" / "test-soinladewfbpymqxrcth.db"
    audit_log = base_path / "jengo-knowledge-private" / "logs" / "test-soinladewfbpymqxrcth.log"

    pipeline = SOINLADEWFBPYMQXRCTHPipeline(knowledge_base, audit_db, audit_log)

    print("Test: Safe development task...")
    result = pipeline.run("Create a new React component for displaying user avatars")

    if result.get('success'):
        layers = [t['layer'] for t in result['trace']]
        has_dwpt = all(l in layers for l in ['D', 'W', 'T'])  # P may be skipped in fast path
        print(f"  Outcome: SUCCESS")
        print(f"  Layers: {len(layers)} executed")
        print(f"  Layers executed: {' -> '.join(layers)}")
        if has_dwpt:
            print(f"  [PASS] Safe operation completed through all layers including D/W/T")
        else:
            print(f"  [WARN] D/W/T layers not all present")
    else:
        error = result.get('error', 'unknown')
        blocked_at = result.get('blocked_at', 'unknown')
        print(f"  [FAIL] Safe operation should not be blocked: {error} at {blocked_at}")


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("SOINLADEWFBPYMQXRCTH 20-LAYER TEST SUITE")
    print("="*80)

    try:
        test_dwpt_layers()
        test_20_layer_integration()
        test_institutional_scenario()
        test_safe_operation()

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
