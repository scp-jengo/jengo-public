"""
Ontology Cartographer (OC)

Philosophical ontology mapping through DF analysis.

Maps conceptual frameworks and philosophical positions by measuring
DF in ontological domains.
"""

from .cartographer import OntologyCartographer, map_ontology
from .frameworks import OntologicalFramework, OntologyMap

__all__ = [
    "OntologyCartographer",
    "map_ontology",
    "OntologicalFramework",
    "OntologyMap"
]
