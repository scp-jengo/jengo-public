"""
Test ARR Engine Integration with Thermodynamic Tools

Demonstrates ARR reasoning with tool invocation
"""

from arr_engine import ARREngine, DecisionContext, InvestigationLayer, VerificationLayer, MetaLayer


def test_basic_arr_reasoning():
    """Test basic ARR reasoning without tools"""
    print("=" * 60)
    print("Test 1: Basic ARR Reasoning")
    print("=" * 60)

    engine = ARREngine()
    result = engine.reason(
        "Should we implement feature X immediately or wait for more requirements?",
        max_iterations=3
    )

    print(f"\nResult:")
    print(f"  Iterations: {result['iterations']}")
    print(f"  Converged: {result['converged']}")
    print(f"  Active layers: {result['active_layers']}")

    # Print final judgments
    print(f"\nFinal Layer Judgments:")
    for layer_name, judgment in result['layer_outputs'].items():
        print(f"  {layer_name}: {judgment.verdict[:80]}...")
        print(f"     Confidence: {judgment.confidence:.2f}")


def test_arr_with_df_measurement():
    """Test ARR with DF measurement (high uncertainty triggers tool)"""
    print("\n" + "=" * 60)
    print("Test 2: ARR with DF Measurement")
    print("=" * 60)

    engine = ARREngine()

    # Create context with high uncertainty input
    result = engine.reason(
        "I'm unsure whether we should maybe use microservices or maybe a monolith, unclear what's best",
        max_iterations=3
    )

    print(f"\nResult:")
    print(f"  Iterations: {result['iterations']}")
    print(f"  Converged: {result['converged']}")
    print(f"  Measurements taken: {len(result['context'].measurements)}")

    # Print measurements
    if result['context'].measurements:
        print(f"\nMeasurements:")
        for m in result['context'].measurements:
            print(f"  Tool: {m['tool']}")
            print(f"  Layer: {m.get('layer', 'N/A')}")
            print(f"  Result: {m.get('result', {})}")


def test_arr_with_verification():
    """Test ARR with verification layer (high-stakes scenario)"""
    print("\n" + "=" * 60)
    print("Test 3: ARR with Verification Layer")
    print("=" * 60)

    engine = ARREngine()

    # Create high-stakes context (severity >= 0.70 activates V-layer)
    context = DecisionContext(
        input="Deploy critical authentication system to production",
        severity=0.90,  # High stakes
        metadata={
            # "formation_file": "path/to/formation.md",  # Uncomment to test
            # "agent_spec": "path/to/agent-spec.md"     # Uncomment to test
        }
    )

    result = engine.reason(
        input_text=context.input,
        context=context,
        max_iterations=3
    )

    print(f"\nResult:")
    print(f"  Iterations: {result['iterations']}")
    print(f"  Converged: {result['converged']}")
    print(f"  Active layers: {result['active_layers']}")
    print(f"  Severity: {context.severity}")

    # V-layer should activate for high-stakes
    if 'V' in result['layer_outputs']:
        v_judgment = result['layer_outputs']['V']
        print(f"\nV-Layer activated:")
        print(f"  Verdict: {v_judgment.verdict}")
        print(f"  Confidence: {v_judgment.confidence:.2f}")


def test_convergence():
    """Test ARR convergence detection"""
    print("\n" + "=" * 60)
    print("Test 4: Convergence Detection")
    print("=" * 60)

    engine = ARREngine()

    # Simple query should converge quickly
    result = engine.reason(
        "What is 2+2?",
        max_iterations=5
    )

    print(f"\nResult:")
    print(f"  Iterations: {result['iterations']}")
    print(f"  Converged: {result['converged']}")
    print(f"  Execution time: {result['execution_time']:.3f}s")

    if result['converged']:
        print(f"\n[OK] Converged after {result['iterations']} iterations")
    else:
        print(f"\n[X] Did not converge within {result['iterations']} iterations")


if __name__ == "__main__":
    print("ARR Engine Integration Tests\n")

    # Run all tests
    test_basic_arr_reasoning()
    test_arr_with_df_measurement()
    test_arr_with_verification()
    test_convergence()

    print("\n" + "=" * 60)
    print("All tests complete")
    print("=" * 60)
