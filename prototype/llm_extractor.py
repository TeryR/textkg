"""
LLM extraction: text → entities + events + relations.

Works with any OpenAI-compatible API (SiliconFlow, DeepSeek, etc.).
Set OPENAI_API_KEY and optionally OPENAI_BASE_URL.
"""

import json
import os
import sys
from typing import Dict, List, Optional

# Allow running from prototype/ directly
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EXTRACTION_PROMPT = """从以下文本中提取所有实体、事件和关系。严格按照指定字段名输出 JSON，禁止使用其他字段名（如 subject/predicate/object）

{{
  "entities": [{{"name": "...", "type": "person/organization/location/event/concept/item/other", "description": "..."}}],
  "events": [{{"name": "...", "summary": "...", "participants": [...], "location": "...", "time_hint": "..."}}],
  "relations": [{{"source": "...", "target": "...", "relation_type": "causes/enables/prevents/participates_in/leads_to/owns/belongs_to/opposes/correlates", "confidence": 0.8, "evidence": "..."}}]
}}

规则：
- 必须使用 source/target/relation_type，禁止使用 subject/predicate/object
- entity type 必须用英文：person/organization/location/event/concept/item/other
- 同一个人/物必须用完全相同的 name
- 只提取文本中明确提及的内容
- confidence: 0.9=明说, 0.7=暗示, 0.5=推断

文本：
{text}"""

ALIGNMENT_PROMPT = """你是一个实体消歧助手。以下是两个实体的信息，请判断它们是否指向同一个真实实体。

实体A: name="{name_a}", type="{type_a}", description="{desc_a}"
实体B: name="{name_b}", type="{type_b}", description="{desc_b}"

请回复 JSON：
{{
  "is_same": true/false,
  "confidence": 0.0-1.0,
  "reasoning": "一句话解释"
}}

严格只输出 JSON。"""


class LLMExtractor:
    """Extracts structured knowledge from text using an LLM."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "gpt-4o-mini",
    ):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY")
        if not self.api_key:
            raise ValueError("No API key found. Set OPENAI_API_KEY or LLM_API_KEY.")
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.model = model

        from openai import OpenAI
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def extract(self, text: str, max_chars: int = 6000) -> dict:
        """Extract entities, events, and relations from text chunk."""
        text = text[:max_chars]
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一个精确的文本结构化分析专家。只输出 JSON，不输出其他任何内容。"},
                {"role": "user", "content": EXTRACTION_PROMPT.format(text=text)},
            ],
            temperature=0.1,
            max_tokens=8192,
        )
        content = response.choices[0].message.content.strip()
        result = self._parse_json(content)
        return self._normalize(result)

    @staticmethod
    def _normalize(result: dict) -> dict:
        """Normalize LLM output to our expected schema, handling model deviations."""
        type_map = {
            "人": "person", "人物": "person", "person": "person",
            "组织": "organization", "organization": "organization",
            "地点": "location", "location": "location",
            "项目": "event", "project": "event",
            "事件": "event", "event": "event",
            "概念": "concept", "concept": "concept",
            "物品": "item", "item": "item",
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
            if "location" not in evt:
                evt["location"] = ""

        # Normalize relation field names (handle subject/predicate/object style)
        for rel in result.get("relations", []):
            if "source" not in rel:
                rel["source"] = rel.get("subject", "")
            if "target" not in rel:
                rel["target"] = rel.get("object", "")
            if "relation_type" not in rel:
                pred = rel.get("predicate", rel.get("type", "related"))
                # Map Chinese predicates to standard types
                pred_map = {
                    "导致": "causes", "引发": "causes", "造成": "causes", "因果": "causes",
                    "促进": "enables", "帮助": "enables", "推动": "enables",
                    "阻止": "prevents", "防止": "prevents",
                    "参与": "participates_in", "参加": "participates_in",
                    "告知": "participates_in", "提及": "participates_in",
                    "从属": "belongs_to", "负责": "owns",
                    "发布": "causes", "后": "causes",
                    "属于": "belongs_to",
                    "affects": "causes", "影响": "causes",
                    "leads_to": "causes",
                    "告知": "participates_in", "通知": "participates_in",
                }
                rel["relation_type"] = pred_map.get(pred, "correlates")
            if "confidence" not in rel:
                rel["confidence"] = 0.7
            if "evidence" not in rel:
                rel["evidence"] = rel.get("reason", "")

        return result

    def align_entities(self, a: dict, b: dict) -> dict:
        """Ask LLM whether two entity records refer to the same thing."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一个实体消歧专家。只输出 JSON。"},
                {"role": "user", "content": ALIGNMENT_PROMPT.format(
                    name_a=a["name"], type_a=a.get("type", ""), desc_a=a.get("description", ""),
                    name_b=b["name"], type_b=b.get("type", ""), desc_b=b.get("description", ""),
                )},
            ],
            temperature=0.0,
            max_tokens=256,
        )
        content = response.choices[0].message.content.strip()
        return self._parse_json(content)

    @staticmethod
    def _parse_json(raw: str) -> dict:
        # Strip markdown code fences if present
        raw = raw.strip()
        if raw.startswith("```"):
            lines = raw.split("\n")
            lines = lines[1:] if lines else lines
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            raw = "\n".join(lines)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # Try to find JSON object in the text
            start = raw.find("{")
            end = raw.rfind("}")
            if start != -1 and end != -1:
                return json.loads(raw[start:end + 1])
            return {"entities": [], "events": [], "relations": [], "_parse_error": True, "_raw": raw[:500]}
