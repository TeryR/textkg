"""
Smoke test for textkg: import, build a small graph, trace, discover.

Run:  python -m pytest tests/test_smoke.py
  or: python tests/test_smoke.py
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from textkg import MemoryStorage, GraphReasoner


def _build_demo_store() -> MemoryStorage:
    store = MemoryStorage()
    store.add_entity_relation("raise taxes", "public anger", "causes", 0.8)
    store.add_entity_relation("public anger", "protests", "causes", 0.7)
    store.add_entity_relation("protests", "government concession", "enables", 0.6)
    # a correlation that should block propagation
    store.add_entity_relation("rain", "umbrella sales", "correlates", 0.9)
    store.add_entity_relation("umbrella sales", "something downstream", "causes", 0.5)
    return store


def test_trace_forward():
    reasoner = GraphReasoner(_build_demo_store())
    reasoner.load()
    chains = reasoner.trace("raise taxes", direction="forward")
    # at least the immediate hop and the 2-hop chain
    ends = {c.end for c in chains}
    assert "public anger" in ends
    assert "protests" in ends
    # the 3-hop chain decays below the 0.40 floor and is correctly dropped:
    #   0.8 * 0.7 * 0.6 * 0.92^2 = 0.285  <  0.40
    assert "government concession" not in ends


def test_correlation_blocks_propagation():
    """correlates should NOT extend into a causal chain."""
    reasoner = GraphReasoner(_build_demo_store())
    reasoner.load()
    chains = reasoner.trace("rain", direction="forward")
    ends = {c.end for c in chains}
    assert "umbrella sales" in ends          # the correlate itself is reachable
    assert "something downstream" not in ends  # but it blocks further causation


def test_discover_finds_transitive():
    reasoner = GraphReasoner(_build_demo_store())
    reasoner.load()
    inferred = reasoner.discover(min_confidence=0.30)
    pairs = {(i.source, i.target) for i in inferred}
    # raise taxes -> protests (implied by 2-hop causes chain) should be found
    assert ("raise taxes", "protests") in pairs


def test_discover_skips_existing_direct():
    reasoner = GraphReasoner(_build_demo_store())
    reasoner.load()
    inferred = reasoner.discover(min_confidence=0.30)
    pairs = {(i.source, i.target) for i in inferred}
    # the direct edge already exists, must not be "rediscovered"
    assert ("raise taxes", "public anger") not in pairs


def test_save_load_roundtrip(tmp_path=None):
    import pytest
    if tmp_path is None:
        tmp_path = tempfile.mkdtemp()

    store = _build_demo_store()
    fp = os.path.join(str(tmp_path), "rules.json")
    store.save(fp)

    store2 = MemoryStorage()
    counts = store2.load(fp)
    assert counts["entities"] == store.stats()["entities"]
    assert counts["relations"] == store.stats()["relations"]

    reasoner = GraphReasoner(store2)
    reasoner.load()
    chains = reasoner.trace("raise taxes")
    assert any(c.end == "protests" for c in chains)


if __name__ == "__main__":
    # Allow running without pytest: `python tests/test_smoke.py`
    test_trace_forward()
    print("✓ test_trace_forward")
    test_correlation_blocks_propagation()
    print("✓ test_correlation_blocks_propagation")
    test_discover_finds_transitive()
    print("✓ test_discover_finds_transitive")
    test_discover_skips_existing_direct()
    print("✓ test_discover_skips_existing_direct")
    test_save_load_roundtrip()
    print("✓ test_save_load_roundtrip")
    print("\nAll smoke tests passed.")
