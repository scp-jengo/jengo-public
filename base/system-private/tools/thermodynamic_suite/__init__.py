"""
Thermodynamic Tools Suite - Integrated into Jengo System

8-tool measurement suite for consciousness, AI behavior, and social dynamics.

Tools:
1. DF Measurement Engine - Core degrees of freedom measurement
2. Formation Fidelity Analyzer (FFA) - Measures DF preservation in formation
3. Agent Reliability Fidelity Analyzer (ARFA) - Tests encoding reliability
4. DF Consciousness Profiler (DCP) - Unified consciousness measurement
5. Coherence-DF Profiler (CDP) - Dissociation detection
6. Niemand-Thuis Collapse Classifier (NTCMC) - 4 collapse modes
7. Ontology Cartographer (OC) - Philosophical ontology mapping
8. Kenotic Network Analyzer (KNA) - Social dynamics measurement
9. Developmental Capacity Integration Monitor (DCIM) - Pediatric preventive

Integration Points:
- Meta-Harness: Tools callable from agent workflows
- ARR Architecture: Tools provide data to reasoning layers
- Standalone: Full Python API available
"""

__version__ = "0.1.0"

# Import core components for easy access
from .df_measurement.df_measurement_engine.measurer import DFMeasurer, measure_df
from .formation_fidelity.ffa.analyzer import FormationFidelityAnalyzer, analyze_formation
from .agent_reliability.arfa.analyzer import AgentReliabilityAnalyzer, analyze_agent_reliability
from .df_consciousness_profiler.profiler import ConsciousnessProfiler, profile_consciousness
from .coherence_df_profiler.profiler import CoherenceDFProfiler, profile_coherence_df
from .niemand_thuis_classifier.classifier import CollapseClassifier, classify_collapse_mode
from .kenotic_network_analyzer.analyzer import KenoticNetworkAnalyzer, analyze_kenotic_network
from .developmental_monitor.monitor import DevelopmentalMonitor, monitor_development
from .ontology_cartographer.cartographer import OntologyCartographer, map_ontology

__all__ = [
    # Core DF measurement
    "DFMeasurer",
    "measure_df",
    # Tool 1: Formation Fidelity
    "FormationFidelityAnalyzer",
    "analyze_formation",
    # Tool 2: Agent Reliability
    "AgentReliabilityAnalyzer",
    "analyze_agent_reliability",
    # Tool 3: DF Consciousness Profiler
    "ConsciousnessProfiler",
    "profile_consciousness",
    # Tool 4: Coherence-DF Profiler
    "CoherenceDFProfiler",
    "profile_coherence_df",
    # Tool 5: Niemand-Thuis Classifier
    "CollapseClassifier",
    "classify_collapse_mode",
    # Tool 6: Kenotic Network Analyzer
    "KenoticNetworkAnalyzer",
    "analyze_kenotic_network",
    # Tool 7: Developmental Monitor
    "DevelopmentalMonitor",
    "monitor_development",
    # Tool 8: Ontology Cartographer
    "OntologyCartographer",
    "map_ontology",
]
