"""
textkg — turn text into a queryable knowledge graph.

Pipeline:
    text  --LLM extract-->  entities + relations  --store-->  GraphReasoner  --query-->  chains / inferred relations

This package is deliberately small. It does two things well:
  1. Hold entities and relations (MemoryStorage)
  2. Walk them with confidence-decayed chain tracing (GraphReasoner)

The LLM extraction itself lives in prototype/ (dspy_extractor / llm_extractor),
because extraction quality is a property of the model and the prompt, not a
property of this library.

Quick start:
    from textkg import MemoryStorage, GraphReasoner

    store = MemoryStorage()
    store.add_entity_relation("raise taxes", "public anger", "causes", 0.8)
    store.add_entity_relation("public anger", "protests", "causes", 0.7)

    reasoner = GraphReasoner(store)
    reasoner.load()

    for chain in reasoner.trace("raise taxes"):
        print(chain.to_dict())

    # transitive discovery: raise taxes -> protests (implied)
    for inf in reasoner.discover():
        print(inf.to_dict())
"""

from .storage import MemoryStorage
from .graph_reasoner import GraphReasoner
from .types import Entity, Relation, Chain, ChainLink, InferredRelation, TRANSMITTABLE

__version__ = "1.0.0"
__all__ = [
    "MemoryStorage",
    "GraphReasoner",
    "Entity",
    "Relation",
    "Chain",
    "ChainLink",
    "InferredRelation",
    "TRANSMITTABLE",
    "__version__",
]
