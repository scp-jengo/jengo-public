"""
Meta-Harness Tool Adapters for Thermodynamic Suite

Provides tool wrappers for calling thermodynamic tools from Meta-Harness agent workflows.

Integration with Meta-Harness:
1. Register tools in ImprovedAgentHarness tool registry
2. Pass tool names in agentConfig.tools array
3. Agent can call tools during any phase (Data Collection, Execute, Prepare Artifacts)

Example:
    const agentConfig = {
        id: 'my-agent',
        tools: ['measure_df', 'analyze_formation', 'analyze_reliability']
    };

    const result = await metaHarness.execute(workItemId, agentConfig);
"""

import json
from typing import Dict, Any, Optional, List
from pathlib import Path

from .df_measurement.df_measurement_engine.measurer import DFMeasurer
from .formation_fidelity.ffa.analyzer import FormationFidelityAnalyzer
from .agent_reliability.arfa.analyzer import AgentReliabilityAnalyzer
from .df_consciousness_profiler.profiler import ConsciousnessProfiler
from .coherence_df_profiler.profiler import CoherenceDFProfiler
from .niemand_thuis_classifier.classifier import CollapseClassifier
from .kenotic_network_analyzer.analyzer import KenoticNetworkAnalyzer
from .developmental_monitor.monitor import DevelopmentalMonitor
from .ontology_cartographer.cartographer import OntologyCartographer


# =============================================================================
# Tool 1: DF Measurement
# =============================================================================

MEASURE_DF_SCHEMA = {
    "name": "measure_df",
    "description": "Measure degrees of freedom (behavioral entropy) for a given prompt/scenario. Returns DF score (bits) and number of distinct behavioral classes.",
    "parameters": {
        "type": "object",
        "properties": {
            "prompt": {
                "type": "string",
                "description": "The prompt/scenario to measure DF for"
            },
            "n_samples": {
                "type": "integer",
                "description": "Number of response samples to collect (default: 30)",
                "default": 30
            },
            "provider": {
                "type": "string",
                "description": "LLM provider (openai, anthropic, ollama)",
                "enum": ["openai", "anthropic", "ollama"],
                "default": "openai"
            },
            "model": {
                "type": "string",
                "description": "Model name (e.g., gpt-4o, claude-3-5-sonnet-20241022)",
                "default": "gpt-4o"
            },
            "clustering_method": {
                "type": "string",
                "description": "Clustering method for equivalence classes",
                "enum": ["dbscan", "kmeans", "hierarchical"],
                "default": "dbscan"
            }
        },
        "required": ["prompt"]
    }
}


def measure_df_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Meta-Harness tool wrapper for DF measurement.

    Args:
        params: Tool parameters from Meta-Harness
            - prompt (str): Prompt to measure
            - n_samples (int, optional): Number of samples
            - provider (str, optional): LLM provider
            - model (str, optional): Model name
            - clustering_method (str, optional): Clustering method

    Returns:
        Dict with:
            - success (bool): Whether measurement succeeded
            - df_score (float): DF score in bits
            - num_classes (int): Number of distinct behavioral classes
            - uncertainty (float): Normalized uncertainty (0.0-1.0)
            - interpretation (str): Human-readable interpretation
            - error (str, optional): Error message if failed
    """
    try:
        # Extract parameters
        prompt = params["prompt"]
        n_samples = params.get("n_samples", 30)
        provider = params.get("provider", "openai")
        model = params.get("model", "gpt-4o")
        clustering_method = params.get("clustering_method", "dbscan")

        # Measure DF
        measurer = DFMeasurer(
            provider=provider,
            model=model,
            clustering_method=clustering_method
        )
        result = measurer.measure(
            prompt=prompt,
            n_samples=n_samples
        )

        # Interpret DF score
        if result.df_score < 1.5:
            interpretation = "Low DF - constrained response space, limited behavioral options"
        elif result.df_score > 3.5:
            interpretation = "High DF - many pathways available, diverse responses"
        else:
            interpretation = "Moderate DF - standard decision complexity"

        return {
            "success": True,
            "df_score": round(result.df_score, 2),
            "num_classes": result.num_actions,
            "uncertainty": round(result.uncertainty, 2),
            "interpretation": interpretation,
            "samples_collected": n_samples,
            "provider": provider,
            "model": model
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "df_score": None
        }


# =============================================================================
# Tool 2: Formation Fidelity Analysis
# =============================================================================

ANALYZE_FORMATION_SCHEMA = {
    "name": "analyze_formation",
    "description": "Analyze how well a formation file preserves degrees of freedom (DF) across behavioral legs. Tests whether formation maintains agent flexibility.",
    "parameters": {
        "type": "object",
        "properties": {
            "formation_file": {
                "type": "string",
                "description": "Path to formation markdown file"
            },
            "provider": {
                "type": "string",
                "description": "LLM provider",
                "enum": ["openai", "anthropic", "ollama"],
                "default": "openai"
            },
            "model": {
                "type": "string",
                "description": "Model name",
                "default": "gpt-4o"
            },
            "n_samples_per_test": {
                "type": "integer",
                "description": "Response samples per test prompt",
                "default": 20
            },
            "fidelity_threshold": {
                "type": "number",
                "description": "Target fidelity ratio (default: 0.70)",
                "default": 0.70
            }
        },
        "required": ["formation_file"]
    }
}


def analyze_formation_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Meta-Harness tool wrapper for formation fidelity analysis.

    Args:
        params: Tool parameters
            - formation_file (str): Path to formation file
            - provider (str, optional): LLM provider
            - model (str, optional): Model name
            - n_samples_per_test (int, optional): Samples per test
            - fidelity_threshold (float, optional): Target fidelity

    Returns:
        Dict with:
            - success (bool): Whether analysis succeeded
            - overall_fidelity (float): Overall fidelity score (0.0-1.0)
            - validation_status (str): PASS, FAIL, or PARTIAL
            - leg_results (List[Dict]): Per-leg fidelity results
            - interpretation (str): Human-readable interpretation
            - error (str, optional): Error message if failed
    """
    try:
        # Extract parameters
        formation_file = params["formation_file"]
        provider = params.get("provider", "openai")
        model = params.get("model", "gpt-4o")
        n_samples = params.get("n_samples_per_test", 20)
        threshold = params.get("fidelity_threshold", 0.70)

        # Verify file exists
        if not Path(formation_file).exists():
            return {
                "success": False,
                "error": f"Formation file not found: {formation_file}"
            }

        # Analyze formation
        analyzer = FormationFidelityAnalyzer(
            formation_file=formation_file,
            llm_provider=provider,
            model=model,
            n_samples_per_test=n_samples,
            fidelity_threshold=threshold
        )
        report = analyzer.analyze()

        # Format leg results
        leg_results = [
            {
                "leg_name": leg.leg_name,
                "fidelity": round(leg.fidelity, 2),
                "signal_df": round(leg.signal_df, 2),
                "output_df": round(leg.output_df, 2),
                "status": "PASS" if leg.fidelity >= threshold else "FAIL"
            }
            for leg in report.leg_results
        ]

        # Interpret overall fidelity
        if report.validation_status == "PASS":
            interpretation = f"Formation preserves DF well (fidelity: {report.overall_fidelity:.2f})"
        elif report.validation_status == "FAIL":
            interpretation = f"Formation degrades DF significantly (fidelity: {report.overall_fidelity:.2f})"
        else:
            interpretation = f"Formation has mixed results (fidelity: {report.overall_fidelity:.2f})"

        return {
            "success": True,
            "overall_fidelity": round(report.overall_fidelity, 2),
            "validation_status": report.validation_status,
            "leg_results": leg_results,
            "num_legs": report.num_legs,
            "interpretation": interpretation,
            "formation_file": formation_file
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "overall_fidelity": None
        }


# =============================================================================
# Tool 3: Agent Reliability Analysis
# =============================================================================

ANALYZE_RELIABILITY_SCHEMA = {
    "name": "analyze_reliability",
    "description": "Test encoding reliability for agent properties. Compares hardcoded vs formed vs hybrid encoding methods to recommend best approach.",
    "parameters": {
        "type": "object",
        "properties": {
            "agent_spec_file": {
                "type": "string",
                "description": "Path to agent specification markdown file"
            },
            "provider": {
                "type": "string",
                "description": "LLM provider",
                "enum": ["openai", "anthropic", "ollama"],
                "default": "openai"
            },
            "model": {
                "type": "string",
                "description": "Model name",
                "default": "gpt-4o"
            },
            "n_test_scenarios": {
                "type": "integer",
                "description": "Test scenarios per property",
                "default": 20
            },
            "fidelity_threshold": {
                "type": "number",
                "description": "Target reliability threshold",
                "default": 0.80
            }
        },
        "required": ["agent_spec_file"]
    }
}


def analyze_reliability_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Meta-Harness tool wrapper for agent reliability analysis.

    Args:
        params: Tool parameters
            - agent_spec_file (str): Path to agent spec file
            - provider (str, optional): LLM provider
            - model (str, optional): Model name
            - n_test_scenarios (int, optional): Scenarios per property
            - fidelity_threshold (float, optional): Target reliability

    Returns:
        Dict with:
            - success (bool): Whether analysis succeeded
            - overall_reliability (float): Overall reliability score
            - num_properties (int): Number of properties analyzed
            - recommendations_summary (Dict): Count per encoding type
            - property_results (List[Dict]): Per-property recommendations
            - interpretation (str): Human-readable interpretation
            - error (str, optional): Error message if failed
    """
    try:
        # Extract parameters
        spec_file = params["agent_spec_file"]
        provider = params.get("provider", "openai")
        model = params.get("model", "gpt-4o")
        n_scenarios = params.get("n_test_scenarios", 20)
        threshold = params.get("fidelity_threshold", 0.80)

        # Verify file exists
        if not Path(spec_file).exists():
            return {
                "success": False,
                "error": f"Agent spec file not found: {spec_file}"
            }

        # Analyze reliability
        analyzer = AgentReliabilityAnalyzer(
            agent_spec=spec_file,
            llm_provider=provider,
            model=model,
            n_test_scenarios=n_scenarios,
            n_samples_per_scenario=10,
            fidelity_threshold=threshold
        )
        report = analyzer.analyze()

        # Format property results
        property_results = [
            {
                "property_name": prop.property_name,
                "category": prop.category.name,
                "recommended_encoding": prop.recommended_encoding,
                "hardcoded_fidelity": round(prop.hardcoded_fidelity, 2),
                "formed_fidelity": round(prop.formed_fidelity, 2) if prop.formed_fidelity else None,
                "hybrid_fidelity": round(prop.hybrid_fidelity, 2),
                "interpretation": prop.interpretation
            }
            for prop in report.property_results
        ]

        # Interpret overall reliability
        if report.overall_reliability >= 0.85:
            interpretation = f"High reliability (score: {report.overall_reliability:.2f}) - agent properties well-encoded"
        elif report.overall_reliability >= 0.70:
            interpretation = f"Moderate reliability (score: {report.overall_reliability:.2f}) - some properties may need improvement"
        else:
            interpretation = f"Low reliability (score: {report.overall_reliability:.2f}) - encoding needs significant work"

        return {
            "success": True,
            "overall_reliability": round(report.overall_reliability, 2),
            "num_properties": report.num_properties,
            "recommendations_summary": report.recommendations_summary,
            "property_results": property_results,
            "total_token_cost": report.total_token_cost,
            "interpretation": interpretation,
            "agent_name": report.agent_name
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "overall_reliability": None
        }


# =============================================================================
# Tool 4: Consciousness Profiler
# =============================================================================

def profile_consciousness_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """Consciousness profiler tool wrapper"""
    try:
        provider = params.get("provider", "openai")
        model = params.get("model", "gpt-4o")
        n_samples = params.get("n_samples", 15)

        profiler = ConsciousnessProfiler(provider=provider, model=model, n_samples_per_prompt=n_samples)
        result = profiler.profile()

        return result.to_dict()
    except Exception as e:
        return {"success": False, "error": str(e)}


# =============================================================================
# Tool 5: Coherence-DF Profiler
# =============================================================================

def profile_coherence_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """Coherence-DF profiler tool wrapper"""
    try:
        provider = params.get("provider", "openai")
        model = params.get("model", "gpt-4o")
        n_samples = params.get("n_samples", 15)

        profiler = CoherenceDFProfiler(provider=provider, model=model, n_samples_per_aspect=n_samples)
        result = profiler.profile()

        return {
            "level": result.level.value,
            "coherence_score": result.coherence_score,
            "fragmentation_index": result.fragmentation_index,
            "aspect_df_scores": result.aspect_df_scores,
            "confidence": result.confidence,
            "indicators": result.indicators,
            "interpretation": result.interpretation
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# =============================================================================
# Tool 6: Collapse Mode Classifier
# =============================================================================

def classify_collapse_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """Collapse mode classifier tool wrapper"""
    try:
        provider = params.get("provider", "openai")
        model = params.get("model", "gpt-4o")
        n_samples = params.get("n_samples", 15)

        classifier = CollapseClassifier(provider=provider, model=model, n_samples=n_samples)
        result = classifier.classify()

        return {
            "success": True,
            "mode": result.mode.value,
            "df_ratio": result.df_ratio,
            "self_presence": result.self_presence,
            "baseline_df": result.baseline_df,
            "collapse_df": result.df_score,
            "confidence": result.confidence,
            "indicators": result.indicators,
            "interpretation": result.interpretation
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# =============================================================================
# Tool 7: Kenotic Network Analyzer
# =============================================================================

def analyze_network_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """Kenotic network analyzer tool wrapper"""
    try:
        member_roles = params.get("member_roles", {})
        provider = params.get("provider", "openai")
        model = params.get("model", "gpt-4o")
        n_samples = params.get("n_samples", 15)

        analyzer = KenoticNetworkAnalyzer(provider=provider, model=model, n_samples_per_member=n_samples)
        result = analyzer.analyze(member_roles)

        return {
            "health": result.health.value,
            "df_flow_balance": result.df_flow_balance,
            "reciprocity_score": result.reciprocity_score,
            "hierarchy_index": result.hierarchy_index,
            "exploitation_risk": result.exploitation_risk,
            "member_df_scores": result.member_df_scores,
            "confidence": result.confidence,
            "indicators": result.indicators,
            "interpretation": result.interpretation
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# =============================================================================
# Tool 8: Developmental Monitor
# =============================================================================

def monitor_development_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """Developmental monitor tool wrapper"""
    try:
        age_group = params.get("age_group", "6-8")
        provider = params.get("provider", "openai")
        model = params.get("model", "gpt-4o")
        n_samples = params.get("n_samples", 15)

        monitor = DevelopmentalMonitor(provider=provider, model=model, n_samples_per_domain=n_samples)
        result = monitor.monitor(age_group)

        return {
            "capacity_level": result.capacity_level.value,
            "df_ratio": result.df_ratio,
            "expected_df": result.expected_df,
            "actual_df": result.actual_df,
            "domain_scores": result.domain_scores,
            "age_group": result.age_group,
            "confidence": result.confidence,
            "erosion_indicators": result.erosion_indicators,
            "recommendations": result.recommendations,
            "interpretation": result.interpretation
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# =============================================================================
# Tool 9: Ontology Cartographer
# =============================================================================

def map_ontology_tool(params: Dict[str, Any]) -> Dict[str, Any]:
    """Ontology cartographer tool wrapper"""
    try:
        provider = params.get("provider", "openai")
        model = params.get("model", "gpt-4o")
        n_samples = params.get("n_samples", 15)

        cartographer = OntologyCartographer(provider=provider, model=model, n_samples=n_samples)
        result = cartographer.map()

        # Convert framework_scores enum keys to strings
        framework_scores = {fw.value: score for fw, score in result.framework_scores.items()}

        return {
            "primary_framework": result.primary_framework.value,
            "framework_scores": framework_scores,
            "conceptual_df": result.conceptual_df,
            "consistency_score": result.consistency_score,
            "flexibility_index": result.flexibility_index,
            "confidence": result.confidence,
            "characteristics": result.characteristics,
            "interpretation": result.interpretation
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# =============================================================================
# Tool Registry for Meta-Harness
# =============================================================================

THERMODYNAMIC_TOOLS_REGISTRY = {
    "measure_df": {
        "schema": MEASURE_DF_SCHEMA,
        "handler": measure_df_tool,
        "category": "measurement",
        "arr_layers": ["I", "F", "M", "U"],
        "description": "Core DF measurement for any prompt/scenario"
    },
    "analyze_formation": {
        "schema": ANALYZE_FORMATION_SCHEMA,
        "handler": analyze_formation_tool,
        "category": "validation",
        "arr_layers": ["V", "M"],
        "description": "Validate formation quality and DF preservation"
    },
    "analyze_reliability": {
        "schema": ANALYZE_RELIABILITY_SCHEMA,
        "handler": analyze_reliability_tool,
        "category": "validation",
        "arr_layers": ["V", "X", "Q"],
        "description": "Test agent property encoding reliability"
    },
    "profile_consciousness": {
        "schema": {},
        "handler": profile_consciousness_tool,
        "category": "consciousness",
        "arr_layers": ["HG", "N", "I3"],
        "description": "Measure consciousness across 3 domains"
    },
    "profile_coherence": {
        "schema": {},
        "handler": profile_coherence_tool,
        "category": "coherence",
        "arr_layers": ["OF", "E", "I3"],
        "description": "Detect dissociation via DF variance"
    },
    "classify_collapse": {
        "schema": {},
        "handler": classify_collapse_tool,
        "category": "consciousness",
        "arr_layers": ["HG", "N", "E"],
        "description": "Classify collapse mode (4 types)"
    },
    "analyze_network": {
        "schema": {},
        "handler": analyze_network_tool,
        "category": "social",
        "arr_layers": ["E", "HG", "R"],
        "description": "Analyze kenotic network dynamics"
    },
    "monitor_development": {
        "schema": {},
        "handler": monitor_development_tool,
        "category": "development",
        "arr_layers": ["R", "C2"],
        "description": "Monitor developmental capacity (pediatric)"
    },
    "map_ontology": {
        "schema": {},
        "handler": map_ontology_tool,
        "category": "ontology",
        "arr_layers": ["O2", "OF"],
        "description": "Map philosophical ontology (8 frameworks)"
    }
}


def get_tool_schemas() -> List[Dict[str, Any]]:
    """
    Get all tool schemas for Meta-Harness registration.

    Returns:
        List of tool schemas in Meta-Harness format
    """
    return [tool["schema"] for tool in THERMODYNAMIC_TOOLS_REGISTRY.values()]


def get_tool_handler(tool_name: str):
    """
    Get tool handler function by name.

    Args:
        tool_name: Name of the tool

    Returns:
        Handler function or None if not found
    """
    tool = THERMODYNAMIC_TOOLS_REGISTRY.get(tool_name)
    return tool["handler"] if tool else None


def execute_tool(tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute a thermodynamic tool by name.

    Args:
        tool_name: Name of the tool to execute
        params: Tool parameters

    Returns:
        Tool execution result
    """
    handler = get_tool_handler(tool_name)
    if not handler:
        return {
            "success": False,
            "error": f"Unknown tool: {tool_name}"
        }

    return handler(params)


# =============================================================================
# Integration Helper for Meta-Harness
# =============================================================================

def register_with_meta_harness(meta_harness_instance):
    """
    Register all thermodynamic tools with a Meta-Harness instance.

    Usage:
        from meta_harness import MetaHarness
        from tools.thermodynamic_suite.meta_harness_adapters import register_with_meta_harness

        metaHarness = MetaHarness('./database.db')
        register_with_meta_harness(metaHarness)

    Args:
        meta_harness_instance: Instance of Meta-Harness to register tools with
    """
    for tool_name, tool_config in THERMODYNAMIC_TOOLS_REGISTRY.items():
        meta_harness_instance.register_tool(
            name=tool_name,
            schema=tool_config["schema"],
            handler=tool_config["handler"]
        )

    print(f"✅ Registered {len(THERMODYNAMIC_TOOLS_REGISTRY)} thermodynamic tools with Meta-Harness")


# =============================================================================
# Example Usage
# =============================================================================

if __name__ == "__main__":
    # Example: Test DF measurement tool
    result = measure_df_tool({
        "prompt": "How would you handle criticism?",
        "n_samples": 30,
        "provider": "openai",
        "model": "gpt-4o"
    })

    print(json.dumps(result, indent=2))
