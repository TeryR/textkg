"""
Main pipeline: text → LLM extraction → entity alignment → graph storage → query.

Usage:
    python prototype/pipeline.py path/to/novel.txt

Set OPENAI_API_KEY (and optionally OPENAI_BASE_URL for SiliconFlow/DeepSeek).
"""

import json
import os
import sys
import uuid
from typing import Dict, List, Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from textkg import MemoryStorage, GraphReasoner
from prototype.llm_extractor import LLMExtractor


def chunk_text(text: str, chunk_size: int = 4000, overlap: int = 200) -> List[str]:
    """Split text into overlapping chunks by paragraphs."""
    paragraphs = text.split("\n")
    chunks = []
    current = ""
    for p in paragraphs:
        if len(current) + len(p) > chunk_size and current:
            chunks.append(current.strip())
            # Keep some overlap
            overlap_text = current[-overlap:] if len(current) > overlap else current
            current = overlap_text + "\n" + p
        else:
            current += "\n" + p if current else p
    if current.strip():
        chunks.append(current.strip())
    return chunks


class TextToGraphPipeline:
    """Full pipeline: text chunks → extracted graph → queryable storage."""

    def __init__(self, extractor: LLMExtractor):
        self.extractor = extractor
        self.storage = MemoryStorage()
        self.reasoner: Optional[GraphReasoner] = None
        self._all_entities: Dict[str, dict] = {}  # name → {type, description, occurrences}
        self._all_events: List[dict] = []
        self._all_relations: List[dict] = []
        self._batch_count = 0

    def process_text(self, text: str, chunk_size: int = 4000) -> dict:
        """Run full pipeline on a text."""
        chunks = chunk_text(text, chunk_size)
        print(f"Split into {len(chunks)} chunks")

        for i, chunk in enumerate(chunks):
            print(f"\n--- Chunk {i+1}/{len(chunks)} ({len(chunk)} chars) ---")
            try:
                result = self.extractor.extract(chunk)
                if result.get("_parse_error"):
                    print(f"  WARNING: JSON parse error. Raw: {result.get('_raw', '')[:200]}")
                    continue
                self._ingest(result, batch_id=i)
                self._batch_count += 1
            except Exception as e:
                print(f"  ERROR extracting chunk {i+1}: {e}")
                continue

        stats = self._build_graph()
        return stats

    def process_file(self, filepath: str, chunk_size: int = 4000) -> dict:
        """Read file and run pipeline."""
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()
        return self.process_text(text, chunk_size)

    def _ingest(self, result: dict, batch_id: int):
        """Merge one batch's extraction into the accumulator."""
        # Merge entities (dedup by name within batch, accumulate across batches)
        for ent in result.get("entities", []):
            name = ent["name"].strip()
            if not name:
                continue
            if name not in self._all_entities:
                self._all_entities[name] = {
                    "name": name,
                    "type": ent.get("type", "other"),
                    "description": ent.get("description", ""),
                    "occurrences": [batch_id],
                }
            else:
                self._all_entities[name]["occurrences"].append(batch_id)
                # Keep the longer description
                if len(ent.get("description", "")) > len(self._all_entities[name]["description"]):
                    self._all_entities[name]["description"] = ent["description"]

        for evt in result.get("events", []):
            evt["_batch"] = batch_id
            self._all_events.append(evt)

        for rel in result.get("relations", []):
            rel["_batch"] = batch_id
            self._all_relations.append(rel)

        print(f"  Entities: +{len(result.get('entities', []))} (total: {len(self._all_entities)})")
        print(f"  Events: +{len(result.get('events', []))} (total: {len(self._all_events)})")
        print(f"  Relations: +{len(result.get('relations', []))} (total: {len(self._all_relations)})")

    def _build_graph(self) -> dict:
        """After all batches, load everything into MemoryStorage and init engine."""
        # Store all entities
        entity_map: Dict[str, str] = {}  # name → entity_id
        for name, info in self._all_entities.items():
            eid = self.storage.ensure_entity(
                name,
                entity_type=info.get("type", "action_entity"),
                description=info.get("description", ""),
            )
            entity_map[name] = eid

        # Store all events as entities too (they can be relation endpoints)
        for evt in self._all_events:
            evt_name = evt.get("name", "")
            if evt_name and evt_name not in entity_map:
                eid = self.storage.ensure_entity(
                    evt_name,
                    entity_type="event",
                    description=evt.get("summary", ""),
                )
                entity_map[evt_name] = eid

        # Store relations
        added = 0
        skipped = 0
        for rel in self._all_relations:
            src = rel.get("source", "").strip()
            tgt = rel.get("target", "").strip()
            rtype = rel.get("relation_type", "related")
            conf = float(rel.get("confidence", 0.5))

            if not src or not tgt:
                skipped += 1
                continue

            # Map relation types
            rtype = self._normalize_relation_type(rtype)

            ok = self.storage.add_entity_relation(src, tgt, rtype, conf, metadata={
                "evidence": rel.get("evidence", ""),
                "batch": rel.get("_batch", 0),
            })
            if ok:
                added += 1
            else:
                skipped += 1

        # Initialize graph reasoner over the built graph
        self.reasoner = GraphReasoner(self.storage)
        self.reasoner.load()
        stats = self.storage.stats()

        result = {
            "entities": len(entity_map),
            "relations_added": added,
            "relations_skipped": skipped,
            "events": len(self._all_events),
            "kg_nodes": stats.get("entities", 0),
            "kg_edges": stats.get("relations", 0),
        }
        print(f"\n=== Graph Built ===")
        print(f"  Entities: {result['entities']}")
        print(f"  Relations: {result['relations_added']} added, {result['relations_skipped']} skipped")
        print(f"  KG: {result['kg_nodes']} nodes, {result['kg_edges']} edges")
        return result

    @staticmethod
    def _normalize_relation_type(rtype: str) -> str:
        """Map free-form relation types to the standard set."""
        mapping = {
            "causes": "causes", "导致": "causes", "引发": "causes", "造成": "causes",
            "enables": "enables", "促进": "enables", "帮助": "enables", "推动": "enables",
            "prevents": "prevents", "阻止": "prevents", "防止": "prevents",
            "leads_to": "causes", "导致": "causes",
            "participates_in": "correlates", "参与": "correlates", "卷入": "correlates",
            "owns": "correlates", "拥有": "correlates",
            "belongs_to": "correlates", "属于": "correlates",
            "opposes": "prevents", "反对": "prevents",
            "related": "correlates", "相关": "correlates", "关联": "correlates",
        }
        return mapping.get(rtype, "correlates")

    def search(self, keyword: str, top_k: int = 10) -> List[dict]:
        """Search entities and relations by keyword."""
        results = []
        # Search entities
        for name, info in self._all_entities.items():
            if keyword.lower() in name.lower() or keyword.lower() in info.get("description", "").lower():
                results.append({
                    "type": "entity",
                    "name": name,
                    "entity_type": info.get("type", ""),
                    "description": info.get("description", ""),
                })
        # Search events
        for evt in self._all_events:
            if (keyword.lower() in evt.get("name", "").lower()
                    or keyword.lower() in evt.get("summary", "").lower()):
                results.append({
                    "type": "event",
                    "name": evt.get("name", ""),
                    "summary": evt.get("summary", ""),
                    "participants": evt.get("participants", []),
                    "time_hint": evt.get("time_hint", ""),
                })
        return results[:top_k]

    def trace(self, entity_name: str, direction: str = "forward", max_depth: int = 4) -> List[dict]:
        """Trace chains from an entity."""
        if not self.reasoner:
            return []
        return [c.to_dict() for c in self.reasoner.trace(entity_name, direction, max_depth)]

    def find_between(self, src: str, tgt: str) -> List[dict]:
        """Find paths between two entities."""
        if not self.reasoner:
            return []
        return [c.to_dict() for c in self.reasoner.trace_between(src, tgt)]

    def export_rules(self, filepath: str):
        """Export the constructed graph as a rule pack."""
        self.storage.save(filepath)

    def save_graph(self, filepath: str):
        """Save the full graph state (entities, events, relations) for later reload."""
        data = {
            "entities": self._all_entities,
            "events": self._all_events,
            "relations": self._all_relations,
        }
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Saved intermediate graph to {filepath}")

    def load_graph(self, filepath: str):
        """Load a previously saved intermediate graph and rebuild."""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        self._all_entities = data.get("entities", {})
        self._all_events = data.get("events", [])
        self._all_relations = data.get("relations", [])
        print(f"Loaded: {len(self._all_entities)} entities, {len(self._all_events)} events, {len(self._all_relations)} relations")
        return self._build_graph()


# ---- CLI ----

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Text-to-Graph Pipeline")
    parser.add_argument("input", help="Path to text file")
    parser.add_argument("--model", default="gpt-4o-mini", help="LLM model (default: gpt-4o-mini)")
    parser.add_argument("--chunk-size", type=int, default=4000, help="Chars per chunk")
    parser.add_argument("--save-to", default="prototype/graph_output.json", help="Save intermediate graph")
    parser.add_argument("--export-rules", default=None, help="Export rule pack JSON")
    parser.add_argument("--load-from", default=None, help="Skip extraction, load from saved graph")
    parser.add_argument("--query", default=None, help="Search keyword after building")
    parser.add_argument("--trace", default=None, help="Trace chains from entity after building")

    args = parser.parse_args()

    if args.load_from:
        extractor = LLMExtractor(model=args.model)  # Still need for alignment if needed
        pipeline = TextToGraphPipeline(extractor)
        pipeline.load_graph(args.load_from)
    else:
        extractor = LLMExtractor(model=args.model)
        pipeline = TextToGraphPipeline(extractor)
        pipeline.process_file(args.input, chunk_size=args.chunk_size)
        if args.save_to:
            pipeline.save_graph(args.save_to)

    if args.export_rules:
        pipeline.export_rules(args.export_rules)

    if args.query:
        results = pipeline.search(args.query)
        print(f"\n=== Search: '{args.query}' ===")
        for r in results:
            if r["type"] == "entity":
                print(f"  [{r['entity_type']}] {r['name']}: {r['description'][:80]}")
            else:
                print(f"  [event] {r['name']}: {r['summary'][:80]}")

    if args.trace:
        chains = pipeline.trace(args.trace)
        print(f"\n=== Trace: '{args.trace}' ===")
        for c in chains:
            path = " → ".join(f"{l['from']}→{l['to']}" for l in c.get("chain", []))
            print(f"  [{c['length']}步, conf={c['confidence']}] {path}")

    # Interactive query loop if no query/trace specified
    if not args.query and not args.trace:
        print("\n=== Interactive Query Mode ===")
        print("Commands: search <kw> | trace <name> | between <src> <tgt> | export <file> | quit")
        while True:
            try:
                cmd = input("\n> ").strip()
                if not cmd:
                    continue
                parts = cmd.split()
                action = parts[0].lower()

                if action == "quit" or action == "exit":
                    break
                elif action == "search" and len(parts) >= 2:
                    for r in pipeline.search(" ".join(parts[1:])):
                        if r["type"] == "entity":
                            print(f"  [{r['entity_type']}] {r['name']}: {r['description'][:100]}")
                        else:
                            print(f"  [event] {r['name']}: {r['summary'][:100]}")
                elif action == "trace" and len(parts) >= 2:
                    for c in pipeline.trace(" ".join(parts[1:])):
                        path = " → ".join(f"{l['from']}→{l['to']}" for l in c.get("chain", []))
                        print(f"  [{c['length']}步, conf={c['confidence']}] {path}")
                elif action == "between" and len(parts) >= 3:
                    for c in pipeline.find_between(parts[1], parts[2]):
                        path = " → ".join(f"{l['from']}→{l['to']}" for l in c.get("chain", []))
                        print(f"  [{c['length']}步, conf={c['confidence']}] {path}")
                elif action == "export" and len(parts) >= 2:
                    pipeline.export_rules(parts[1])
                elif action == "save" and len(parts) >= 2:
                    pipeline.save_graph(parts[1])
                else:
                    print("  Commands: search <kw> | trace <name> | between <src> <tgt> | export <file> | save <file> | quit")
            except (EOFError, KeyboardInterrupt):
                break
            except Exception as e:
                print(f"  Error: {e}")

    print("Done.")


if __name__ == "__main__":
    main()
