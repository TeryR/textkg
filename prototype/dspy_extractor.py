"""
DSPy-based extraction pipeline: multi-step, domain-aware.

Supports two modes:
- narrative: for novels, stories, articles (characters, plot events, causal chains)
- enterprise: for official docs, reports, policies (departments, decisions, approval chains)
"""

import json, os, sys
from typing import List

import dspy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ---- Narrative mode signatures ----

class NarrativeEntities(dspy.Signature):
    """Extract all important entities from the text (characters, organizations, locations, items, concepts).
    Each entity must have a unique name, an English type, and a one-line description.
    Same person/thing appearing in different places must use the exact same name."""

    text: str = dspy.InputField(desc="Raw text")
    entities: str = dspy.OutputField(
        desc='JSON: [{"name":"...","type":"person/organization/location/item/concept/other","description":"..."}]'
    )


class NarrativeEvents(dspy.Signature):
    """Extract all important events from the text. Each event has name, summary, participants,
    and a time hint. Events should be temporally ordered."""

    text: str = dspy.InputField(desc="Raw text")
    entities_json: str = dspy.InputField(desc="Already-extracted entities JSON array")
    events: str = dspy.OutputField(
        desc='JSON: [{"name":"...","summary":"...","participants":[...],"time_hint":"..."}]'
    )


class NarrativeRelations(dspy.Signature):
    """Extract causal/ownership/participation relations between entities and events.
    source and target must reference already-extracted entity or event names.
    relation_type must be one of the standard English types."""

    text: str = dspy.InputField(desc="Raw text")
    entities_json: str = dspy.InputField(desc="Extracted entities JSON")
    events_json: str = dspy.InputField(desc="Extracted events JSON")
    relations: str = dspy.OutputField(
        desc='JSON: [{"source":"...","target":"...","relation_type":"causes/enables/prevents/participates_in/owns/belongs_to/opposes/correlates","confidence":0.8,"evidence":"..."}]'
    )


# ---- Enterprise mode signatures ----

class EnterpriseEntities(dspy.Signature):
    """Extract all organizational entities from the document: departments, roles, policies,
    projects, documents, key metrics/data points, external entities.
    Each entity must have a unique canonical name, an English type, and a one-line description.
    Same department/person/policy mentioned multiple times must use the exact same name."""

    text: str = dspy.InputField(desc="Document text")
    entities: str = dspy.OutputField(
        desc='JSON: [{"name":"...","type":"department/person/policy/project/document/data_point/external/other","description":"..."}]'
    )


class EnterpriseEvents(dspy.Signature):
    """Extract key organizational events: decisions made, approvals granted, deadlines set,
    meetings held, reports submitted, policies changed, milestones reached.
    Each event must reference entity names already extracted."""

    text: str = dspy.InputField(desc="Document text")
    entities_json: str = dspy.InputField(desc="Extracted entities JSON")
    events: str = dspy.OutputField(
        desc='JSON: [{"name":"...","summary":"...","participants":[...],"time_hint":"..."}]'
    )


class EnterpriseRelations(dspy.Signature):
    """Extract organizational relationships: who reports to whom, who approves what,
    which department implements which policy, what decision triggered what outcome,
    document references. source/target must use existing entity/event names."""

    text: str = dspy.InputField(desc="Document text")
    entities_json: str = dspy.InputField(desc="Extracted entities JSON")
    events_json: str = dspy.InputField(desc="Extracted events JSON")
    relations: str = dspy.OutputField(
        desc='JSON: [{"source":"...","target":"...","relation_type":"reports_to/approves/implements/causes/references/owns/responsible_for/related_to","confidence":0.8,"evidence":"..."}]'
    )


# ---- Labeled training examples ----

TRAIN_EXAMPLES = [
    dspy.Example(
        text="老王昨天开会迟到了。因为他的车在半路抛锚了。会后他被老板批评了一顿。",
        entities='[{"name":"老王","type":"person","description":"公司员工"},{"name":"老板","type":"person","description":"老王的上级"}]',
        events='[{"name":"车抛锚","summary":"老王的车在半路出故障","participants":["老王"],"time_hint":"昨天"},{"name":"迟到","summary":"老王开会迟到","participants":["老王"],"time_hint":"昨天"},{"name":"被批评","summary":"老板批评老王","participants":["老王","老板"],"time_hint":"会后"}]',
        relations='[{"source":"车抛锚","target":"迟到","relation_type":"causes","confidence":0.9,"evidence":"因为他的车在半路抛锚了"},{"source":"迟到","target":"被批评","relation_type":"causes","confidence":0.9,"evidence":"会后他被老板批评了一顿"}]',
    ),
]

ENTITY_EXAMPLES = [dspy.Example(text=ex.text, entities=ex.entities).with_inputs("text") for ex in TRAIN_EXAMPLES]
EVENT_EXAMPLES = [dspy.Example(text=ex.text, entities_json=ex.entities, events=ex.events).with_inputs("text", "entities_json") for ex in TRAIN_EXAMPLES]
RELATION_EXAMPLES = [dspy.Example(text=ex.text, entities_json=ex.entities, events_json=ex.events, relations=ex.relations).with_inputs("text", "entities_json", "events_json") for ex in TRAIN_EXAMPLES]


class DSPyExtractor:
    """Multi-step DSPy extraction pipeline with domain + language awareness."""

    MODES = {
        "narrative": (NarrativeEntities, NarrativeEvents, NarrativeRelations),
        "enterprise": (EnterpriseEntities, EnterpriseEvents, EnterpriseRelations),
    }

    def __init__(self, api_key: str, base_url: str = "https://api.deepseek.com",
                 model: str = "deepseek-chat", mode: str = "narrative",
                 language: str = "zh"):
        self.lm = dspy.LM(f"openai/{model}", api_key=api_key, api_base=base_url)
        dspy.configure(lm=self.lm)
        self.language = language
        self.set_mode(mode)

    def set_mode(self, mode: str):
        """Switch extraction signatures based on document type."""
        entity_cls, event_cls, rel_cls = self.MODES.get(mode, self.MODES["narrative"])

        # Build language-adapted signatures by patching docstrings
        if self.language == "zh":
            entity_cls = self._zh_entity_signature(entity_cls)
            event_cls = self._zh_event_signature(event_cls)
            rel_cls = self._zh_rel_signature(rel_cls)

        self.entity_extractor = dspy.ChainOfThought(entity_cls)
        self.event_extractor = dspy.ChainOfThought(event_cls)
        self.relation_extractor = dspy.ChainOfThought(rel_cls)
        self.mode = mode

    def _zh_entity_signature(self, base_cls):
        base_cls.__doc__ = "从文档中提取所有重要实体。每个实体必须有唯一的名称、英文类型、一句话描述。同一事物多次出现必须用相同名称。输出 JSON 数组。"
        return base_cls

    def _zh_event_signature(self, base_cls):
        base_cls.__doc__ = "从文档中提取所有重要事件/决策/节点。每个事件有名称、摘要、参与者（引用已提取的实体名）、时间线索。输出 JSON 数组。"
        return base_cls

    def _zh_rel_signature(self, base_cls):
        base_cls.__doc__ = "提取实体和事件之间的关系。source/target 必须引用已有的实体或事件名。输出 JSON 数组。"
        return base_cls

    def extract(self, text: str, max_chars: int = 6000) -> dict:
        """Run the 3-step extraction pipeline."""
        text = text[:max_chars]

        entities_raw = self.entity_extractor(text=text).entities
        entities = self._safe_parse(entities_raw)
        entities_str = json.dumps(entities, ensure_ascii=False)

        events_raw = self.event_extractor(text=text, entities_json=entities_str).events
        events = self._safe_parse(events_raw)
        events_str = json.dumps(events, ensure_ascii=False)

        relations_raw = self.relation_extractor(
            text=text, entities_json=entities_str, events_json=events_str
        ).relations
        relations = self._safe_parse(relations_raw)

        return {"entities": entities, "events": events, "relations": relations}

    def optimize(self, train_examples=None, metric=None):
        try:
            from dspy.teleprompt import BootstrapFewShot
            if train_examples is None:
                train_examples = ENTITY_EXAMPLES
            if metric is None:
                def default_metric(gold, pred, trace=None):
                    try:
                        gold_ents = {e["name"] for e in json.loads(gold.entities)}
                        pred_ents = {e["name"] for e in json.loads(pred.entities)}
                        if not gold_ents:
                            return 0.0
                        return len(gold_ents & pred_ents) / len(gold_ents)
                    except Exception:
                        return 0.0
                metric = default_metric
            optimizer = BootstrapFewShot(metric=metric, max_bootstrapped_demos=3)
            self.entity_extractor = optimizer.compile(self.entity_extractor, trainset=train_examples)
        except Exception:
            pass

    @staticmethod
    def _safe_parse(raw: str) -> list:
        raw = raw.strip()
        if not raw:
            return []
        if raw.startswith("```"):
            lines = raw.split("\n")
            lines = lines[1:] if lines else lines
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            raw = "\n".join(lines)
        if raw.startswith("json"):
            raw = raw[4:].strip()
        try:
            result = json.loads(raw)
            if isinstance(result, list):
                return result
            if isinstance(result, dict):
                for key in ["entities", "events", "relations", "data"]:
                    if key in result:
                        return result[key]
                return [result]
            return []
        except (json.JSONDecodeError, ValueError):
            pass
        try:
            import ast
            result = ast.literal_eval(raw)
            if isinstance(result, list):
                return result
            if isinstance(result, dict):
                for key in ["entities", "events", "relations", "data"]:
                    if key in result:
                        return result[key]
                return [result]
            return []
        except (ValueError, SyntaxError):
            pass
        try:
            start = raw.find("[")
            end = raw.rfind("]")
            if start != -1 and end != -1:
                return json.loads(raw[start:end + 1])
        except Exception:
            pass
        return []

    @staticmethod
    def normalize(result: dict) -> dict:
        """Normalize to standard schema regardless of mode."""
        type_map = {
            "人": "person", "人物": "person", "person": "person",
            "组织": "organization", "organization": "organization",
            "地点": "location", "location": "location",
            "项目": "project", "project": "project",
            "事件": "event", "event": "event",
            "概念": "concept", "concept": "concept",
            "物品": "item", "item": "item",
            "部门": "department", "department": "department",
            "政策": "policy", "policy": "policy",
            "文件": "document", "document": "document",
            "数据": "data_point", "data_point": "data_point",
            "外部": "external", "external": "external",
            "审批": "decision", "decision": "decision",
            "数据点": "data_point",
            "other": "other",
        }
        for ent in result.get("entities", []):
            ent["type"] = type_map.get(ent.get("type", "other"), "other")
            if "description" not in ent:
                ent["description"] = ent.get("desc", ent.get("name", ""))

        for evt in result.get("events", []):
            if "summary" not in evt:
                evt["summary"] = evt.get("description", evt.get("name", ""))
            if "time_hint" not in evt:
                evt["time_hint"] = evt.get("time", "")
            if "participants" not in evt:
                evt["participants"] = evt.get("entities", [])

        pred_map = {
            "导致": "causes", "引发": "causes", "造成": "causes", "因果": "causes",
            "leads_to": "causes", "affects": "causes", "影响": "causes",
            "促进": "enables", "帮助": "enables", "推动": "enables",
            "阻止": "prevents", "防止": "prevents",
            "参与": "participates_in", "参加": "participates_in",
            "告知": "participates_in", "通知": "participates_in",
            "从属": "belongs_to", "负责": "responsible_for",
            "发布": "causes", "后": "causes",
            "属于": "belongs_to", "隶属": "belongs_to",
            "reports_to": "reports_to", "approves": "approves",
            "implements": "implements", "references": "references",
            "responsible_for": "responsible_for", "related_to": "related_to",
        }
        for rel in result.get("relations", []):
            if "source" not in rel:
                rel["source"] = rel.get("subject", "")
            if "target" not in rel:
                rel["target"] = rel.get("object", "")
            if "relation_type" not in rel:
                pred = rel.get("predicate", rel.get("type", "related_to"))
                rel["relation_type"] = pred_map.get(pred, "related_to")
            if "confidence" not in rel:
                rel["confidence"] = 0.7
            if "evidence" not in rel:
                rel["evidence"] = rel.get("reason", "")

        return result
