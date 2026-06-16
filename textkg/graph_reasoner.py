"""
Graph reasoner: traverse the entity graph and infer transitive relations.

This is the real algorithmic core of textkg. It does two things, both with
plain graph traversal (no statistics, no causal modeling):

1. trace()       - find all chains from / to an entity (DFS, confidence-decayed)
2. discover()    - batch-find relations implied by chains but not stored

Honesty note on "causal": chains propagate through causes/enables and flip
sign on an odd number of "prevents". correlates blocks propagation. This is
a graph reachability rule, not a causal identification method. The output is
"what follows if we trust the edges we extracted" — not a statistical claim.
"""

import logging
from collections import defaultdict
from typing import Any, Dict, List, Optional, Set, Tuple

from .storage import MemoryStorage
from .types import (
    TRANSMITTABLE,
    Chain,
    ChainLink,
    InferredRelation,
    Relation,
)

logger = logging.getLogger(__name__)

# Confidence below this floor is dropped — long shaky chains are not useful.
MIN_CHAIN_CONFIDENCE = 0.40
# Depth cap so DFS doesn't blow up on dense graphs.
DEFAULT_MAX_DEPTH = 6


class GraphReasoner:
    """Reason over the entity graph held in a MemoryStorage."""

    def __init__(self, storage: MemoryStorage) -> None:
        self.storage = storage
        # adjacency: name -> list of (target_name, relation_type, confidence)
        self._fwd: Dict[str, List[Tuple[str, str, float]]] = defaultdict(list)
        self._bwd: Dict[str, List[Tuple[str, str, float]]] = defaultdict(list)
        self._loaded = False

    def load(self) -> Tuple[int, int]:
        """Build in-memory adjacency lists from storage. Call after data is loaded."""
        self._fwd.clear()
        self._bwd.clear()
        for rel in self.storage.all_relations():
            self._fwd[rel.source].append((rel.target, rel.relation_type, rel.confidence))
            self._bwd[rel.target].append((rel.source, rel.relation_type, rel.confidence))
        self._loaded = True
        n_nodes = len(self._fwd) | len(self._bwd)
        n_edges = sum(len(v) for v in self._fwd.values())
        logger.info("Graph loaded: %d reachable nodes, %d edges", n_nodes, n_edges)
        return n_nodes, n_edges

    def ensure_loaded(self) -> None:
        if not self._loaded:
            self.load()

    # ------------------------------------------------------------------
    # Chain tracing
    # ------------------------------------------------------------------

    def trace(self, entity: str, direction: str = "forward",
              max_depth: int = DEFAULT_MAX_DEPTH) -> List[Chain]:
        """Find all chains starting from (forward) or ending at (backward) `entity`.

        Results are sorted by confidence, highest first.
        """
        self.ensure_loaded()
        adj = self._fwd if direction == "forward" else self._bwd
        if entity not in adj:
            return []
        results: List[Chain] = []
        self._dfs(entity, [], {entity}, results, max_depth, adj)
        results.sort(key=lambda c: c.confidence, reverse=True)
        return results

    def trace_between(self, source: str, target: str,
                      max_depth: int = DEFAULT_MAX_DEPTH) -> List[Chain]:
        """Find chains connecting `source` to `target`."""
        self.ensure_loaded()
        if source not in self._fwd:
            return []
        results: List[Chain] = []
        self._dfs(source, [], {source}, results, max_depth, self._fwd)
        chains = [c for c in results if c.end == target]
        chains.sort(key=lambda c: c.confidence, reverse=True)
        return chains

    # ------------------------------------------------------------------
    # Transitive discovery
    # ------------------------------------------------------------------

    def discover(self, min_confidence: float = 0.50,
                 max_length: int = 3) -> List[InferredRelation]:
        """Find relations implied by chains but not directly present in the graph.

        Example: if A->B (causes) and B->C (causes) exist, but A->C does not,
        we infer A->C (causes) with a confidence decayed along the chain.
        """
        self.ensure_loaded()
        discovered: List[InferredRelation] = []
        seen: Set[Tuple[str, str, str]] = set()
        direct = self._index_direct()

        for start in list(self._fwd.keys()):
            chains: List[Chain] = []
            self._dfs(start, [], {start}, chains, max_length, self._fwd)
            for chain in chains:
                if chain.length < 2 or chain.confidence < min_confidence:
                    continue
                implied = self._implied_type([l.relation_type for l in chain.links])
                if implied is None:
                    continue
                key = (chain.start, chain.end, implied)
                # skip if the exact relation already exists directly
                if key in direct or key in seen:
                    continue
                seen.add(key)
                discovered.append(InferredRelation(
                    source=chain.start,
                    target=chain.end,
                    relation_type=implied,
                    confidence=chain.confidence,
                    evidence=[
                        {"from": l.source, "to": l.target,
                         "type": l.relation_type, "conf": round(l.confidence, 3)}
                        for l in chain.links
                    ],
                ))

        discovered.sort(key=lambda d: d.confidence, reverse=True)
        return discovered

    # ------------------------------------------------------------------
    # DFS internals
    # ------------------------------------------------------------------

    def _dfs(
        self,
        current: str,
        path: List[ChainLink],
        visited: Set[str],
        results: List[Chain],
        max_depth: int,
        adj: Dict[str, List[Tuple[str, str, float]]],
    ) -> None:
        if len(path) >= max_depth:
            return
        for next_name, rel_type, conf in adj.get(current, []):
            if next_name in visited or next_name == current:
                continue
            # propagation gate: correlates never extends a causal chain
            if path and not _transmittable(path[-1].relation_type, rel_type):
                continue
            link = ChainLink(
                source=current, target=next_name,
                relation_type=rel_type, confidence=conf,
            )
            new_path = path + [link]
            chain_conf = _chain_confidence(new_path)
            if chain_conf >= MIN_CHAIN_CONFIDENCE:
                results.append(Chain(links=list(new_path), confidence=chain_conf))
            self._dfs(next_name, new_path, visited | {current}, results, max_depth, adj)

    def _index_direct(self) -> Set[Tuple[str, str, str]]:
        return {(r.source, r.target, r.relation_type)
                for r in self.storage.all_relations()}

    @staticmethod
    def _implied_type(types: List[str]) -> Optional[str]:
        """What relation type does a sequence of hops imply end-to-end?"""
        if not types:
            return None
        if all(t == "causes" for t in types):
            return "causes"
        if "prevents" in types:
            n = sum(1 for t in types if t == "prevents")
            return "prevents" if n % 2 == 1 else "causes"
        return "causes"


def _transmittable(from_type: str, to_type: str) -> bool:
    return to_type in TRANSMITTABLE.get(from_type, set())


def _chain_confidence(links: List[ChainLink]) -> float:
    """Product of link confidences, decayed by depth, capped at 0.95."""
    if not links:
        return 0.0
    conf = 1.0
    for l in links:
        conf *= l.confidence
    penalty = 0.92 ** (len(links) - 1)
    return min(conf * penalty, 0.95)
