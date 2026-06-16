"""
Data types for textkg.

Kept deliberately small: entities, relations, and the chain/inference
results produced by the graph reasoner. Nothing else.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Entity:
    """A node in the knowledge graph.

    Attributes:
        name: canonical name, used as the identity across the graph
        entity_type: free-form type label (person / event / concept / ...)
        description: optional one-line description
    """
    name: str
    entity_type: str = "other"
    description: str = ""


@dataclass
class Relation:
    """A directed edge between two entities.

    Attributes:
        source: source entity name
        target: target entity name
        relation_type: one of causes / enables / prevents / correlates
        confidence: 0.0 - 1.0
        metadata: optional extra fields (evidence text, conditions, batch id...)
    """
    source: str
    target: str
    relation_type: str = "correlates"
    confidence: float = 0.5
    metadata: Dict[str, Any] = field(default_factory=dict)


# Standard relation types and how they propagate along a chain.
# - causes / enables: transmittable (A->B->C implies A->C)
# - correlates: blocks propagation (correlation is not causation)
# - prevents: an odd number of "prevents" in a chain flips the sign
TRANSMITTABLE: Dict[str, set] = {
    "causes": {"causes", "enables"},
    "enables": {"enables", "causes"},
    "correlates": set(),   # correlation never transmits as causation
    "prevents": {"prevents"},
}


@dataclass
class ChainLink:
    """One hop in a reasoning chain."""
    source: str
    target: str
    relation_type: str
    confidence: float


@dataclass
class Chain:
    """A multi-hop path through the graph, with an aggregated confidence.

    Attributes:
        links: ordered hops
        confidence: product of link confidences, decayed with depth (capped 0.95)
    """
    links: List[ChainLink] = field(default_factory=list)
    confidence: float = 0.0

    @property
    def length(self) -> int:
        return len(self.links)

    @property
    def start(self) -> str:
        return self.links[0].source if self.links else ""

    @property
    def end(self) -> str:
        return self.links[-1].target if self.links else ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "start": self.start,
            "end": self.end,
            "length": self.length,
            "confidence": round(self.confidence, 3),
            "chain": [
                {
                    "from": l.source,
                    "to": l.target,
                    "type": l.relation_type,
                    "conf": round(l.confidence, 3),
                }
                for l in self.links
            ],
        }


@dataclass
class InferredRelation:
    """A relation implied by a chain but not directly present in the graph.

    Attributes:
        source: implied cause
        target: implied effect
        relation_type: implied relation type
        confidence: aggregated confidence along the evidence chain
        evidence: the supporting chain as a list of hops
    """
    source: str
    target: str
    relation_type: str
    confidence: float
    evidence: List[Dict[str, Any]]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source,
            "target": self.target,
            "relation_type": self.relation_type,
            "confidence": round(self.confidence, 3),
            "evidence_chain": self.evidence,
        }
