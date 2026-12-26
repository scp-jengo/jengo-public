"""Formation Fidelity Analyzer - Measure DF preservation in formation-based learning."""

from .analyzer import FormationFidelityAnalyzer, FidelityReport
from .parser import FormationParser, FormationFile, BehavioralLeg
from .test_generator import TestPromptGenerator

__version__ = "0.1.0"

__all__ = [
    "FormationFidelityAnalyzer",
    "FidelityReport",
    "FormationParser",
    "FormationFile",
    "BehavioralLeg",
    "TestPromptGenerator",
]
