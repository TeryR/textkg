"""
In-memory storage for the knowledge graph.

This is the only storage backend. It keeps entities and relations in plain
dicts — no database, no ABC ceremony, no transaction plumbing. If you need
persistence, call save()/load(); the on-disk format is JSON.

The entity-level model is the single source of truth:
    add_entity_relation("raise taxes", "public anger", "causes", 0.8)

That's the whole API surface the graph reasoner and the prototype care about.
"""

import json
import os
import uuid
from typing import Any, Dict, List, Optional, Tuple

from .types import Entity, Relation


class MemoryStorage:
    """In-memory entity + relation store.

    Thread safety: none. Use one instance per process; it's fast enough that
    you rarely need to share it.
    """

    def __init__(self) -> None:
        # name -> entity id
        self._entity_by_name: Dict[str, str] = {}
        # entity id -> entity record
        self._entities: Dict[str, Dict[str, Any]] = {}
        # (source_name, target_name, relation_type) -> relation record
        self._relations: Dict[Tuple[str, str, str], Dict[str, Any]] = {}

    # ------------------------------------------------------------------
    # Entities
    # ------------------------------------------------------------------

    def ensure_entity(
        self,
        name: str,
        entity_type: str = "other",
        description: str = "",
    ) -> str:
        """Return the id for `name`, creating the entity if it doesn't exist."""
        if name in self._entity_by_name:
            return self._entity_by_name[name]
        entity_id = str(uuid.uuid4())
        self._entities[entity_id] = {
            "id": entity_id,
            "name": name,
            "entity_type": entity_type,
            "description": description,
        }
        self._entity_by_name[name] = entity_id
        return entity_id

    def get_entity(self, name: str) -> Optional[Entity]:
        eid = self._entity_by_name.get(name)
        if eid is None:
            return None
        rec = self._entities[eid]
        return Entity(
            name=rec["name"],
            entity_type=rec.get("entity_type", "other"),
            description=rec.get("description", ""),
        )

    def all_entities(self) -> List[Entity]:
        return [
            Entity(
                name=r["name"],
                entity_type=r.get("entity_type", "other"),
                description=r.get("description", ""),
            )
            for r in self._entities.values()
        ]

    # ------------------------------------------------------------------
    # Relations
    # ------------------------------------------------------------------

    def add_entity_relation(
        self,
        source: str,
        target: str,
        relation_type: str,
        confidence: float,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """Add a relation. Returns False if an identical relation already exists.

        Entities are created on demand so callers never have to pre-register them.
        """
        key = (source, target, relation_type)
        if key in self._relations:
            return False

        self.ensure_entity(source)
        self.ensure_entity(target)

        self._relations[key] = {
            "source": source,
            "target": target,
            "relation_type": relation_type,
            "confidence": float(confidence),
            "metadata": metadata or {},
        }
        return True

    def update_relation_confidence(
        self,
        source: str,
        target: str,
        relation_type: str,
        new_confidence: float,
    ) -> bool:
        key = (source, target, relation_type)
        if key not in self._relations:
            return False
        self._relations[key]["confidence"] = round(float(new_confidence), 3)
        return True

    def get_relation(
        self, source: str, target: str, relation_type: str
    ) -> Optional[Relation]:
        rec = self._relations.get((source, target, relation_type))
        if rec is None:
            return None
        return _relation_from_record(rec)

    def all_relations(self) -> List[Relation]:
        return [_relation_from_record(r) for r in self._relations.values()]

    def relations_from(self, source: str) -> List[Relation]:
        """All outgoing relations for `source`."""
        return [
            _relation_from_record(r)
            for r in self._relations.values()
            if r["source"] == source
        ]

    def relations_to(self, target: str) -> List[Relation]:
        """All incoming relations for `target`."""
        return [
            _relation_from_record(r)
            for r in self._relations.values()
            if r["target"] == target
        ]

    def search_relations(self, keyword: str, limit: int = 20) -> List[Relation]:
        kw = keyword.lower()
        out: List[Relation] = []
        for r in self._relations.values():
            if kw in r["source"].lower() or kw in r["target"].lower():
                out.append(_relation_from_record(r))
                if len(out) >= limit:
                    break
        return out

    # ------------------------------------------------------------------
    # Bulk / persistence
    # ------------------------------------------------------------------

    def stats(self) -> Dict[str, Any]:
        by_type: Dict[str, int] = {}
        for r in self._relations.values():
            by_type[r["relation_type"]] = by_type.get(r["relation_type"], 0) + 1
        return {
            "entities": len(self._entities),
            "relations": len(self._relations),
            "by_type": by_type,
        }

    def clear(self) -> None:
        self._entity_by_name.clear()
        self._entities.clear()
        self._relations.clear()

    def save(self, filepath: str) -> str:
        """Save to a JSON file (rule-pack format v1.0)."""
        os.makedirs(os.path.dirname(os.path.abspath(filepath)) or ".", exist_ok=True)
        payload = {
            "version": "1.0",
            "entities": [
                {
                    "name": r["name"],
                    "type": r.get("entity_type", "other"),
                    "description": r.get("description", ""),
                }
                for r in self._entities.values()
            ],
            "relations": [
                {
                    "source": r["source"],
                    "target": r["target"],
                    "relation_type": r["relation_type"],
                    "confidence": r["confidence"],
                    **({"conditions": r["metadata"]["conditions"]}
                       if "conditions" in r.get("metadata", {}) else {}),
                }
                for r in self._relations.values()
            ],
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return filepath

    def load(self, filepath: str) -> Dict[str, int]:
        """Load from a JSON rule-pack file. Clears current data first.

        Returns counts of loaded entities and relations.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(filepath)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.clear()

        for ent in data.get("entities", []):
            self.ensure_entity(
                ent["name"],
                ent.get("type", "other"),
                ent.get("description", ""),
            )

        rel_count = 0
        for rel in data.get("relations", []):
            ok = self.add_entity_relation(
                rel["source"],
                rel["target"],
                rel.get("relation_type", "correlates"),
                float(rel.get("confidence", 0.5)),
                metadata={"conditions": rel["conditions"]}
                          if "conditions" in rel else None,
            )
            if ok:
                rel_count += 1

        return {"entities": len(data.get("entities", [])), "relations": rel_count}


def _relation_from_record(rec: Dict[str, Any]) -> Relation:
    return Relation(
        source=rec["source"],
        target=rec["target"],
        relation_type=rec["relation_type"],
        confidence=rec["confidence"],
        metadata=rec.get("metadata", {}),
    )
