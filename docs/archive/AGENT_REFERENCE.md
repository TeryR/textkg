# Causal Engine - AI Agent Reference

Package: `causal-engine` v3.3.0 (pip)
Import: `generic_causal_architecture`
Repo: `https://github.com/TeryR/causal-engine`

### Installation

```bash
pip install causal-engine          # 核心引擎（零外部依赖）
pip install causal-engine[llm]     # + LLM 集成（OpenAI / Claude / Ollama）
pip install causal-engine[all]     # + 全部可选依赖
```

### 已有数据（PostgreSQL 规则库）

**重要**：PostgreSQL 里已经存有大量因果规则，可直接用于游戏：

| 数据 | 数量 | 说明 |
|------|------|------|
| 实体 | **18,000+** | 概念、事件、状态 |
| 因果关系 | **8,500+** | causes/enables/prevents/correlates |
| 来源 | 166 部古籍 | 已提取、已对齐、可直接用 |

**这些是通用因果规则库，可用于任何需要因果推理的场景：游戏、学术研究、政策分析、法律推断、历史预测等。**

使用方式：
```python
# 方式 1：连接 PostgreSQL（推荐，直接用已有规则）
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.storage import PostgreSQLStorage

storage = PostgreSQLStorage("postgresql://user:pass@host:5432/dbname")
engine = CausalEngine(storage)
engine.enable_kg_reasoner()  # 加载 18000+ 实体到内存

# 立即可用：因果链追踪、关系查询、隐含关系发现
chains = engine.trace_chain("仁政", direction="forward", max_depth=4)

# 方式 2：导出为 Rule Pack JSON（离线游戏用）
rules = storage.export_rules()
# 保存到文件，游戏启动时加载
```

### Quick Start

```python
# Game SDK（游戏开发首选）
from causal_engine.game import CausalGame
game = CausalGame()                          # 空世界，无数据库
game.decide("player", "raise taxes", [("high taxes", "anger", "causes", 0.8)])

# 核心引擎（非游戏场景）
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.storage import MemoryStorage
engine = CausalEngine(MemoryStorage())
```

## Usage Modes

Pick one based on your scenario. **You do NOT need everything.**

```
你的项目是什么？
│
├─ Python 项目，直接 import 用？
│  └─→ Mode 1: Embedded（纯 Python，零外部依赖）
│       只需要: CausalEngine + MemoryStorage
│       不需要: PostgreSQL, API server, LLM
│
├─ 前端/其他语言调用？
│  └─→ Mode 2: API Server（REST API）
│       需要: PostgreSQL + python scripts/query_api.py
│       不需要: 直接 import
│
└─ 生产环境，有历史数据？
   └─→ Mode 3: Full Stack
        需要: PostgreSQL + KG Reasoner + API + (可选)LLM
```

### Mode 1: Embedded（推荐大多数场景）

**适合**：游戏引擎、CLI 工具、Jupyter notebook、任何 Python 项目

```python
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.storage import MemoryStorage

storage = MemoryStorage()
storage.initialize()
engine = CausalEngine(storage)

# 注入因果规则
from generic_causal_architecture import Action, ActionRelation
action = Action(name="raise_taxes", relations=[
    ActionRelation(source="提高税收", target="民众不满", relation_type="causes", confidence=0.82),
])
result = engine.inject_action(action)

# 搜索
relations = storage.search_entity_relations("民众")

# 元模式推理（事件规则匹配不到时的 fallback）
patterns = engine.match_meta_patterns("国库资源耗尽，民众反抗")

# 规则发现（不需要 LLM 也能 validate）
from generic_causal_architecture import CandidateRule
validation = engine.validate_rule(CandidateRule(
    source="提高税收", target="民变", relation_type="causes", confidence=0.7,
))

# 反馈调整
from generic_causal_architecture import FeedbackRequest
engine.process_feedback(FeedbackRequest(
    rule_source="提高税收", rule_target="民变",
    rule_relation_type="causes",
    predicted_outcome="民变", actual_outcome="民众忍让", match=False,
))
```

**可用功能**：inject_action, validate_rule, process_feedback, meta-patterns, search, confidence adjustment, 因果链追踪（需 load_rules）

### 因果链追踪（MemoryStorage）

从 v3.3.0 开始，MemoryStorage 也支持因果链追踪。只需加载规则数据：

```python
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.storage import MemoryStorage

storage = MemoryStorage()
storage.initialize()

# 加载规则数据（从 PostgreSQL 导出的 JSON）
storage.load_rules("data/causal_rules.json")

engine = CausalEngine(storage)
engine.enable_kg_reasoner()  # 加载到内存图

# 因果链追踪
chains = engine.trace_chain("商鞅变法", direction="forward", max_depth=4)
for chain in chains[:3]:
    print(f"{chain.start_name} -> {chain.end_name} (conf={chain.total_confidence:.2f})")

# 发现隐含关系（不持久化，仅返回结果）
discovered = engine.kg_reasoner.discover_transitive(min_confidence=0.6, max_length=3)
```

### Mode 2: API Server

**适合**：前端调用、多语言客户端、微服务架构

```bash
# 需要 PostgreSQL（已有历史数据）
export DATABASE_URL="postgresql://user:pass@host:5432/dbname"
python scripts/query_api.py
# 访问 http://localhost:8080/
```

18 个 REST 端点，详见下方 [REST API](#rest-api) 部分。

### Mode 3: Full Stack

**适合**：生产环境，需要因果链追踪 + 规则发现 + LLM 推理

```python
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.storage.postgresql_storage import PostgreSQLStorage

storage = PostgreSQLStorage("postgresql://user:pass@host:5432/dbname")
storage.initialize()
engine = CausalEngine(storage)
engine.enable_kg_reasoner()  # 加载 18000+ 实体到内存

# 因果链追踪（需要 KG reasoner）
chains = engine.trace_chain("仁政", direction="forward", max_depth=4)

# 发现隐含关系
engine.persist_discoveries(min_confidence=0.6, max_length=3)

# LLM 规则发现（需要 API Key）
from generic_causal_architecture.llm import create_llm_provider
llm = create_llm_provider({"provider": "openai", "api_key": "sk-...", "model": "gpt-4"})
engine.get_rule_discovery(llm_provider=llm)
result = await engine.discover_rules(...)
```

### 功能依赖速查

| 功能 | Mode 1 (Embedded) | Mode 2 (API) | Mode 3 (Full) |
|------|:--:|:--:|:--:|
| inject_action | ✅ | ✅ (POST) | ✅ |
| validate_rule | ✅ | ✅ (POST) | ✅ |
| process_feedback | ✅ | ✅ (POST) | ✅ |
| meta-patterns | ✅ | ❌ | ✅ |
| search_entity_relations | ✅ | ✅ (GET) | ✅ |
| trace_chain / find_chain_between | ✅ (需 load_rules) | ✅ (GET) | ✅ |
| discover_relations (transitive) | ✅ (需 load_rules) | ✅ (GET) | ✅ |
| LLM rule discovery | ✅ (需 LLM key) | ✅ (POST, 需 key) | ✅ |
| multi-agent simulation | ❌ | ✅ (GET) | ✅ |
| semantic search (vector) | ❌ | ✅ (GET, 需 key) | ✅ |

> **关键区别**：Mode 1 支持因果链追踪，只需先调用 `storage.load_rules("path/to/rules.json")` 加载规则数据。如果使用 PostgreSQL 的已有历史数据，Mode 3 更方便。

## Import Quick Reference

All core types are re-exported from `generic_causal_architecture`. **You rarely need to import from submodules.**

```python
from generic_causal_architecture import (
    CausalEngine,                    # 主引擎
    Action, ActionRelation,          # 注入因果动作
    ActionResult, ConsequenceChain,  # 注入结果
    Relation,                        # 通用因果关系（含 conditions）
    CandidateRule, ValidationResult, # 规则验证
    DiscoverRequest, DiscoverResult, # LLM 规则发现
    FeedbackRequest,                 # 反馈调整
    MetaPattern, MetaPatternStore, MetaPatternMatcher,  # 元模式
    RuleDiscovery,                   # 规则发现模块
    LancetMethod, IterativeWorkflow, # 方法论
    HistoryAdapter,                  # 历史领域适配器
    EventData, CausalRelation,       # 存储层数据类型
    VALID_RELATION_TYPES,            # {"causes", "enables", "prevents", "correlates"}
    VALID_RULE_LEVELS,               # {"event", "rule", "meta"}
)

from generic_causal_architecture.storage import MemoryStorage, PostgreSQLStorage, StorageInterface
from generic_causal_architecture.llm import create_llm_provider
```

## Gotchas

1. **MemoryStorage 数据不持久**：重启进程数据全部丢失。用 `export_rules()` 手动保存到 JSON，用 `load_rules()` 恢复。适合游戏存档机制。
2. **confidence 范围是 0.0 ~ 1.0**：超出范围的值会被 clamp 或静默忽略。
3. **KG reasoner 方法不调用 `enable_kg_reasoner()` 不会报错**：`trace_chain`、`find_chain_between`、`discover_relations` 会静默返回空列表 `[]`。必须先调用 `enable_kg_reasoner()` 且需要 PostgreSQLStorage。
4. **`ActionResult` 有两套字段名**：Python 属性是 `consequence_chains`，`to_dict()` 输出是 `chains`。JSON 序列化用 `to_dict()`，Python 代码直接访问属性。
5. **`inject_action` 的 `ActionRelation` 不是 `Relation`**：前者在 `action_models.py`（用于注入），后者在 `protocol.py`（用于存储/查询）。字段略有不同。
6. **LLM 功能需要 API Key**：`discover_rules`、`match_meta_patterns_semantic` 需要 LLM provider。不传会报错。游戏可以不用 LLM，纯本地推理完全可用。
7. **规则不会自动持久化**：`inject_action` 和 `discover_rules` 产生的新规则只在内存里。必须调用 `storage.export_rules()` 才能保存。游戏场景中通常绑定"保存"按钮。

## Game SDK (For Game Developers)

**Import**: `from causal_engine.game import CausalGame`

If you are building a game, use `CausalGame`. Do NOT use `CausalEngine` directly.
`CausalGame` wraps everything into game-friendly methods. No internal architecture knowledge needed.

```python
from causal_engine.game import CausalGame

game = CausalGame("data/rules.json")  # Load rules from JSON
```

### All Methods (25 total)

| Method | What it does | Game scenario |
|--------|-------------|---------------|
| `decide(actor, action, effects)` | Player/NPC makes a decision, engine predicts consequences | Player clicks "raise taxes" |
| `consequences(entity)` | What does X lead to? | "What happens if public anger rises?" |
| `predict(action, effects)` | Preview consequences WITHOUT applying them | "What if I declare war?" tooltip |
| `check(source, target)` | Does A cause B? (database lookup) | "Does tyranny cause rebellion?" |
| `check_conflicts(source, target)` | Are there contradicting rules? | "Trade causes prosperity vs dependency" |
| `search(keyword)` | Search rules by keyword | Search all "war" rules |
| `is_cause(a, b)` | Does A REALLY cause B? (LANCET 7-dimension deep reasoning) | "Is high taxes truly the root cause of rebellion?" |
| `why(source, target)` | Explain WHY A causes B, returns narrative | NPC dialogue: "Because sustained oppression..." |
| `certainty_of(source, target)` | How certain is the engine about A→B? (0.0-1.0) | Quick check: "How reliable is this rule?" |
| `network(entities?)` | Build complete causal network graph | Faction power map, relationship diagram |
| `discover_hidden(min_strength, max_depth)` | Find implicit A→C via A→B→C (transitive) | "Tax increase indirectly causes civil war" |
| `match_pattern(situation)` | Match current situation to historical patterns | "This looks like the fall of Rome" |
| `match_pattern_smart(situation)` | Same but with LLM (more accurate) | Semantic pattern matching |
| `list_patterns()` | List all known patterns | Browse pattern library |
| `feedback(source, target, predicted, actual, matched)` | Report prediction accuracy, engine learns | "You predicted rebellion but it didn't happen" |
| `adjust_confidence(source, target, type, delta)` | Manually adjust rule confidence | Game event proves/disproves a rule |
| `validate_rule(source, target)` | Check if a new rule conflicts with existing ones | NPC reasoning: "Does this make sense?" |
| `discover_rules(context)` | LLM discovers new rules from game context (async) | Runtime rule generation |
| `save(filepath)` | Save all rules to JSON (game save) | Save button |
| `CausalGame.load(filepath)` | Load from save file (class method) | Load button |
| `stats()` | Entity count, relation count, engine stats | Debug overlay |
| `chain_between(source, target)` | Find causal path from A to B | "How does tax lead to civil war?" |
| `trace(entity, direction)` | Trace all chains from/to an entity | Forward: consequences. Backward: causes |
| `create_world(num_npcs)` | Create NPC simulation world | Multi-agent emergent behavior |
| `engine` / `storage` | Direct access to internals | Advanced use only |

### Terminology: confidence → scene-specific names

The engine internally uses `confidence` (0.0-1.0) for everything. The Game SDK maps it to context-appropriate names so game developers don't need to think in academic terms:

| Context | Field name | Meaning | Example |
|---------|-----------|---------|---------|
| Rules / relations (`check`, `check_conflicts`) | **`strength`** | How well-established this rule is | `rel.strength = 0.9` → "strong pattern" |
| Chain predictions (`consequences`, `trace`, `chain_between`) | **`likelihood`** | How likely this consequence is | `step["likelihood"] = 0.6` → "moderate chance" |
| Deep reasoning (`is_cause`, `why`, `certainty_of`) | **`certainty`** | How certain the engine is | `result["certainty"] = 0.88` → "very certain" |

### Complete API Specification — Input/Output Formats

Every method's input parameters, return type, and exact JSON shape are documented below.
Application-layer code should use the return values exactly as shown — **DO NOT guess or invent your own format.**

---

#### Constructor

```python
game = CausalGame(
    rules_path="data/rules.json",   # str, optional - path to rule pack JSON
    storage=None,                 # StorageInterface, optional - overrides rules_path
    trace_depth=5,                # int, how deep to trace consequence chains
    llm=None,                   # LLMProvider, optional - for rule discovery
)
# Returns: CausalGame instance
```

#### decide() — Player/NPC Decision

```python
result = game.decide(
    actor="player",               # str - who is acting
    action_name="raise taxes",  # str - what they're doing
    effects=[                          # List[Tuple[str, str, str, float]]
        ("high taxes", "public anger", "causes", 0.8),
    ],                               # (source, target, relation_type, strength)
    metadata=None,              # Optional[Dict[str, Any]]
)
# Returns: DecisionResult (dataclass)
```

**DecisionResult fields:**
```python
result.actor              # str - "player"
result.action              # str - "raise taxes"
result.immediate           # List[Dict] - direct effects
                                # [{"source": str, "target": str, "relation_type": str, "strength": float}, ...]
result.chains               # List[Dict] - multi-step consequence chains
                                # [{"trigger": str, "steps": [...], "length": int}, ...]
result.entities_affected   # List[str] - ["high taxes", "public anger", "treasury full"]
result.relations_added     # int - 1 (new rules learned)
result.raw                  # ActionResult | underlying engine result (advanced)
```

```python
# Serialize to dict
d = result.to_dict()
# {"actor": "player", "action": "raise taxes", "immediate": [...], "chains": [...], ...}
```

#### consequences()— Trace Forward Effects

```python
chains = game.consequences(
    entity="public anger",       # str- concept to trace from
    depth=None,                  # Optional[int] - override trace_depth
)
# Returns: List[Dict]
```

```python
# Each chain:
{
    "trigger": "public anger",    # str- the starting concept
    "steps": [                       # List[Dict] - each step in the chain
        {
            "source": "public anger",     # str
            "target": "rebellion",       # str
            "relation_type": "causes",  # str
            "likelihood": 0.75           # float (0.0-1.0) - how likely
        }
    ],
    "length": 1                      # int- number of steps
}
```

#### predict()— Preview Without Applying

```python
preview = game.predict(
    action_name="declare war",        # str
    effects=[                            # List[Tuple[str, str, str, float]]
        ("war", "casualties", "causes", 0.9),
    ],
)
# Returns: List[Dict] - same format as consequences()
# NOTE: Does NOT persist anything. Pure preview from existing rules.
```

#### check()— Query Relationship

```python
rel = game.check(
    source="tyranny",              # str
    target="rebellion",            # str
    relation_type="causes",        # str, default "causes"
)
# Returns: RelationInfo (dataclass)
```

```python
rel.source    # str- "tyranny"
rel.target    # str- "rebellion"
rel.type      # str- "causes"
rel.strength  # float(0.0-1.0) - rule strength
rel.found     # bool- whether this relationship exists
```

```python
# Serialize
d = rel.to_dict()
# {"source": "tyranny", "target": "rebellion", "type": "causes", "strength": 0.9, "found": True}
```

#### check_conflicts()— Find Contradicting Rules

```python
conflicts = game.check_conflicts(
    source="trade",               # str
    target="prosperity",           # str
)
# Returns: List[RelationInfo] - same fields as check()
# Multiple results if there are conflicting rules about the relationship.
```

#### search()— Keyword Search

```python
results = game.search(
    keyword="rebellion",         # str
    limit=20,                       # int, default 20
)
# Returns: List[Dict] - raw search results from storage
```

```python
# Each result:
{
    "source": "tyranny",           # str
    "target": "rebellion",         # str
    "relation_type": "causes",    # str
    "confidence": 0.9,           # float (internal field, same as strength)
    ...
}
```

#### is_cause()— Deep LANCET 7-Dimension Reasoning

```python
result = game.is_cause(
    event_a="high taxes",          # str- suspected cause
    event_b="rebellion",            # str- suspected effect
)
# Returns: Dict
```

```python
{
    "is_cause": True,                         # bool- definitive answer
    "relation_type": "causes",                # Optional[str]- relation type
    "certainty": 0.88,                       # float(0.0-1.0) - overall certainty
    "checks": [                                # List[Dict] - 7 individual checks
        {
            "type": "temporal",           # str- check dimension name
            "passed": True,             # bool
            "score": 0.9,              # float(0.0-1.0)
            "reasoning": "..."           # str- why this check passed/failed
        },
        // Dimensions: temporal, necessity, sufficiency,
        //           directness, confounding, evidence_strength, mechanism
    ],
    "reasoning": ["step1", "step2", ...],     # List[str]- reasoning chain
    "evidence": ["source1", "source2", ...], # List[str]- evidence sources
    "alternatives": ["alt explanation", ...], # List[str]- alternative explanations
    "suggestions": ["improve X", ...],    # List[str]- how to strengthen conclusion
}
```

#### why()— Explanation with Narrative

```python
result = game.why(
    source="tyranny",               # str
    target="rebellion",             # str
)
# Returns: Dict
```

```python
{
    "cause": True,                          # bool- whether causality exists
    "reasoning": ["step1", "step2", ...],  # List[str]- step-by-step explanation
    "certainty": 0.88,                      # float(0.0-1.0)
    "evidence": ["source1", ...],           # List[str]- evidence sources
    "alternatives": ["alt explanation", ...],# List[str]- other possible explanations
    "narrative": "tyranny leads to rebellion: sustained oppression -> elimination of alternatives -> uprising (certainty: 88%)"
                                           # str- human-readable one-line summary
}
```

#### certainty_of()— Quick Certainty Check

```python
c = game.certainty_of(
    source="trade",                 # str
    target="prosperity",            # str
)
# Returns: float (0.0-1.0)
# 0.0 if no relationship exists
```

#### network()— Causal Network Graph

```python
graph = game.network(
    entities=None,                   # Optional[List[str]]- filter to specific entities
                                    # None = return ALL entities
)
# Returns: Dict[str, List[Dict]]
```

```python
{
    "tyranny": [
        {
            "target": "rebellion",       # str
            "type": "causes",            # str
            "strength": 0.9,            # float(0.0-1.0)
        }
    ],
    "trade": [
        {
            "target": "prosperity",      # str
            "type": "causes",            # str
            "strength": 0.8,            # float(0.0-1.0)
        }
    ],
    ...
}
```

#### discover_hidden()— Find Implicit Relations

```python
hidden = game.discover_hidden(
    min_strength=0.5,                # float- minimum confidence threshold
    max_depth=3,                     # int- max chain length to explore
)
# Returns: List[Dict]
```

```python
[
    {
        "source": "tax increase",         # str
        "target": "civil war",            # str
        "relation_type": "causes",        # str
        "likelihood": 0.6,               # float(0.0-1.0) - how likely
        "chain_length": 2,               # int- how many hops
        "evidence_chain": "tax increase -> public anger -> rebellion",  # str
    },
    ...
]
```

#### match_pattern()— Historical Pattern Matching

```python
matches = game.match_pattern(
    situation="heavy taxation leads to discontent",  # str
    top_k=3,                                        # int, default 3
)
# Returns: List[PatternMatch] (dataclass)
```

```python
match.name         # str- pattern name
match.description  # str- what this pattern describes
match.score        # float(0.0-1.0) - match quality
match.advice       # str- suggested actions
```

```python
# Serialize
d = match.to_dict()
# {"name": "...", "description": "...", "score": 0.85, "advice": "..."}
```

#### match_pattern_smart()— Semantic Pattern Matching (async, needs LLM)

```python
matches = await game.match_pattern_smart(
    situation="heavy taxation leads to discontent",  # str
    top_k=3,                                              # int
)
# Returns: List[PatternMatch] - same fields as match_pattern()
```

#### list_patterns()— List All Patterns

```python
patterns = game.list_patterns()
# Returns: List[Dict] - all stored meta-patterns
```

#### feedback()— Report Prediction Accuracy

```python
result = game.feedback(
    source="high taxes",            # str- rule source
    target="rebellion",             # str- rule target
    predicted="rebellion occurs",   # str- what was predicted
    actual="peace maintained",      # str- what actually happened
    matched=False,                  # bool- did prediction match?
)
# Returns: Dict
```

```python
{
    "action": "confidence_decreased",  # or "confidence_increased"
    "adjusted": True,                # bool
    "message": "..."                  # str
}
```

#### adjust_confidence()— Manual Rule Adjustment

```python
ok = game.adjust_confidence(
    source="trade",                   # str
    target="prosperity",              # str
    relation_type="causes",           # str
    delta=0.1,                        # float(-1.0 to +1.0)
)
# Returns: bool- whether adjustment was applied
```

#### validate_rule()— Check Rule Validity

```python
result = game.validate_rule(
    source="democracy",              # str
    target="stability",              # str
    relation_type="causes",          # str, default "causes"
    confidence=0.7,                  # float, default 0.7
)
# Returns: Dict
```

```python
{
    "is_valid": True,                # bool- no conflicts
    "is_duplicate": False,           # bool- already exists
    "rule": {...},                    # Dict- the rule that was validated
    "conflicts": [],                  # List- conflicting rules (if any)
    "recommended_level": "A",        # str- "A"(≥0.8), "B"(≥0.5), "C"(≥0.3)
    "message": "Rule validated successfully"  # str
}
```

#### discover_rules()— LLM Rule Discovery (async)

```python
result = await game.discover_rules(
    context="The merchant guild is protesting",  # str
    world_state={"tariff_rate": 0.3},            # Optional[Dict]
)
# Returns: Dict
```

```python
{
    "candidates": [...],              # List- discovered rule candidates
    "validated": 2,                   # int- rules that passed validation
    "committed": 1,                   # int- rules committed to storage
    "skipped_duplicates": 0,          # int
    "conflicts_found": 0,             # int
}
```

#### save()— Save Rules to JSON

```python
filepath = game.save("saves/slot1.json")
# Returns: str- the filepath written to
```

#### CausalGame.load()— Load from Save File

```python
game = CausalGame.load(
    filepath="saves/slot1.json",     # str
    trace_depth=5,                    # optional kwargs
    llm=None,                         # optional kwargs
)
# Returns: CausalGame instance
# Class method - use instead of constructor
```

#### reload()— Hot Reload Rules

```python
game.reload()
# Returns: None
# Reloads rules from original rules_path (if set in constructor)
```

#### stats()— Engine Statistics

```python
info = game.stats()
# Returns: Dict
```

```python
{
    "entity_count": 8,               # int- total entities
    "relation_count": 6,             # int- total relations
    "inference_count": 42,           # int- total inferences made
    "cache_hits": 15,                 # int
    "cache_hit_rate": 0.357,         # float
    "cache_size": 27,                 # int
    "kg_reasoner_loaded": False,      # bool
}
```

#### chain_between()— Find Causal Path

```python
paths = game.chain_between(
    source="tax increase",           # str
    target="civil war",              # str
)
# Returns: List[Dict]
```

```python
[
    {
        "steps": [                    # List[Dict]- each step in the path
            {
                "source": "tax increase",    # str
                "target": "public anger",    # str
                "relation_type": "causes",   # str
                "likelihood": 0.85,         # float(0.0-1.0)
            },
            {
                "source": "public anger",     # str
                "target": "rebellion",        # str
                "relation_type": "causes",    # str
                "likelihood": 0.75,          # float(0.0-1.0)
            }
        ],
        "length": 2                      # int- number of steps
    }
]
```

#### trace()— Trace All Chains

```python
chains = game.trace(
    entity="rebellion",              # str
    direction="forward",              # str- "forward" or "backward"
    depth=None,                       # Optional[int]- override trace_depth
)
# Returns: List[Dict]
```

```python
[
    {
        "entity": "rebellion",        # str
        "direction": "forward",       # str
        "steps": [                    # List[Dict]- same format as chain_between
            {"source": "...", "target": "...", "relation_type": "...", "likelihood": 0.7},
        ],
        "length": 3                  # int
    }
]
```

#### create_world()— NPC Simulation

```python
world = game.create_world(
    num_npcs=5,                       # int, default 5
    npc_configs=None,                 # Optional[List[Dict]]
                                    # [{"role": "king", "strategy": "analyst"}, ...]
)
# Returns: MultiAgentSimulator instance
# Call world.run_simulation(steps=20) to run
```

---

### Code Examples — decide() — The Main Method

```python
result = game.decide(
    actor="player",           # who is acting
    action_name="raise taxes",# what they're doing
    effects=[                 # what causal relations this creates
        ("high taxes", "public anger", "causes", 0.8),
        ("high taxes", "treasury full", "causes", 0.9),
        # (source, target, relation_type, strength)
        # relation_type: causes / enables / prevents / correlates
        # strength: how likely this effect is (0.0 - 1.0)
    ]
)

result.immediate        # [{"source": "high taxes", "target": "public anger", ...}]
result.chains           # [consequence chains: anger -> rebellion -> civil war]
result.entities_affected  # ["high taxes", "public anger", "treasury full"]
result.relations_added  # 1 (new rules learned)
```

### check() — Query Relationships

```python
rel = game.check("tyranny", "rebellion")
if rel.found:
    print(f"Tyranny {rel.type} rebellion (strength: {rel.strength:.0%})")
```

### is_cause() — Deep Reasoning (LANCET 7-dimension)

```python
result = game.is_cause("high taxes", "rebellion")
# Returns:
# {
#   "is_cause": True/False,
#   "certainty": 0.88,
#   "checks": [
#     {"type": "temporal", "passed": True, "score": 0.9},
#     {"type": "necessity", "passed": True, "score": 0.8},
#     {"type": "sufficiency", "passed": False, "score": 0.4},
#     {"type": "directness", "passed": True, "score": 0.7},
#     {"type": "confounding", "passed": True, "score": 0.6},
#     {"type": "evidence_strength", "passed": True, "score": 0.85},
#     {"type": "mechanism", "passed": True, "score": 0.9},
#   ],
#   "reasoning": ["High taxes precede rebellion", "..."],
#   "evidence": ["historical record A", "..."],
#   "alternatives": ["other possible cause: natural disaster"],
#   "suggestions": ["need more evidence for sufficiency"]
# }
```

### why() — Explanation with Narrative

```python
result = game.why("tyranny", "rebellion")
print(result["narrative"])
# "Tyranny leads to rebellion: sustained oppression -> elimination of alternatives -> uprising (certainty: 88%)"

result["reasoning"]     # step-by-step reasoning chain
result["certainty"]     # overall certainty score
result["alternatives"]  # other possible explanations
```

### network() — Causal Network Graph

```python
# Full graph
graph = game.network()
# {"tyranny": [{"target": "rebellion", "type": "causes", "strength": 0.9}], ...}

# Filtered to specific entities
graph = game.network(["tyranny", "rebellion", "trade", "prosperity"])
```

### discover_hidden() — Find Implicit Relations

```python
hidden = game.discover_hidden(min_strength=0.6)
for h in hidden:
    print(f"Hidden: {h['source']} -> {h['target']} ({h['likelihood']:.0%})")
    print(f"  via: {h['evidence_chain']}")
# Hidden: tax increase -> civil war (60%)
#   via: tax increase -> public anger -> rebellion -> civil war
```

### save/load — Game Persistence

```python
# Save
game.save("saves/slot1.json")

# Load
game = CausalGame.load("saves/slot1.json")
```

---

## Game Integration Guide

### 1. SimulationResult Structure (create_world → run_simulation)

```python
@dataclass
class SimulationResult:
    simulation_id: str           # UUID
    num_agents: int              # e.g. 5
    total_steps: int             # e.g. 10
    timeline: List[SimulationStepResult]  # Step-by-step history
    agent_final_states: Dict[str, AgentCognition]  # agent_id → cognition
    emergence_patterns: List[Dict[str, Any]]  # Emergent behaviors
    consensus_findings: List[Dict[str, Any]]  # Multi-agent agreements
    confidence: float            # Overall simulation confidence

@dataclass
class SimulationStepResult:
    step: int
    agent_decisions: List[Dict[str, Any]]  # What each agent did
    world_changes: List[Dict[str, Any]]     # World state changes
    state_snapshot: Dict[str, Any]          # Full state at this step

@dataclass
class AgentCognition:
    agent_id: str
    role: str                    # analyst / explorer / skeptic / synthesizer / predictor
    beliefs: Dict[str, float]    # entity_name → confidence
    goals: List[str]             # What this agent is pursuing
    knowledge: Set[str]          # Entities this agent knows about
    focus_entities: Set[str]     # Current focus
```

**Usage**:
```python
result = sim.run_simulation_sync(steps=10)
print(result.summary())  # Human-readable summary

# Access specific data
for pattern in result.emergence_patterns:
    print(f"Emergence: {pattern['description']}")

for agent_id, cognition in result.agent_final_states.items():
    print(f"{agent_id} believes: {cognition.beliefs}")
```

### 2. Performance (MemoryStorage)

| Method | Typical Time | Notes |
|--------|-------------|-------|
| `decide()` | **1-10ms** | Pure memory + graph traversal (depth 4) |
| `check()` | **<1ms** | Single dict lookup |
| `consequences()` | **1-5ms** | BFS graph traversal (depth limited) |
| `is_cause()` | **5-20ms** | 7-dimension analysis (no LLM, rule-based) |
| `why()` | **5-20ms** | Chain reconstruction |
| `save()` / `load()` | **<1ms** | JSON serialization |

**Key points**:
- **No database I/O** with MemoryStorage — everything is in RAM
- **No LLM calls** for core methods — pure rule-based reasoning
- **Can call `decide()` every frame** at 60 FPS (16ms budget) with headroom
- For async games, all methods are safe to call from any thread

**Does rule count affect performance?**

| Method | Complexity | Affected by total rules? |
|--------|------------|--------------------------|
| `check(source, target)` | O(1) dict lookup | ❌ No |
| `certainty_of()` | O(1) | ❌ No |
| `consequences(entity)` | O(reachable nodes) BFS | ❌ Only local graph density |
| `decide()` | O(reachable nodes) | ❌ Only processes relevant rules |
| `search(keyword)` | O(n) scan | ⚠️ Has `limit`, effectively O(limit) |
| `network()` | O(n) | ✅ Yes, but usually for debugging only |

**Conclusion**: 18,000+ entities won't affect game performance. What matters:
- **Out-degree** of a single node (how many direct consequences)
- **Depth** of traversal (default 5 is usually enough)

**Memory footprint**: 18,000 entities + 8,500 relations ≈ tens of MB, negligible.

### 3. Error Boundary Behavior

| Method | Input | Behavior |
|--------|-------|----------|
| `check("unknown", "unknown")` | Non-existent entities | Returns `RelationInfo(found=False)` — **no exception** |
| `consequences("unknown")` | Non-existent entity | Returns `[]` (empty list) — **no exception** |
| `decide(..., effects=[...])` | Any entity names | Auto-creates entities if not exist |
| `is_cause("a", "b")` | Non-existent entities | Returns `{"is_cause": False, "certainty": 0.0}` — **no exception** |

**Design principle**: Game SDK methods **never throw** for invalid inputs. They return "not found" or empty results instead. This makes them safe for game loops.

### 4. End-to-End Game Example

```python
# ═══════════════════════════════════════════════════════════════
# 1. GAME STARTUP — Load rules, initialize engine
# ═══════════════════════════════════════════════════════════════
from causal_engine.game import CausalGame

# Option A: Empty world (add rules via decide)
game = CausalGame()

# Option B: Load from Rule Pack (recommended for production)
game = CausalGame("data/rules.json")

# Initialize some rules (if empty world)
# Note: decide() auto-creates entities and persists relations
game.decide("system", "init", [
    ("high taxes", "public anger", "causes", 0.8),
    ("public anger", "rebellion", "causes", 0.6),
    ("rebellion", "civil war", "causes", 0.4),
    ("high taxes", "treasury full", "causes", 0.9),
    ("treasury full", "military strength", "enables", 0.7),
])


# ═══════════════════════════════════════════════════════════════
# 2. PLAYER ACTION — "Raise taxes"
# ═══════════════════════════════════════════════════════════════
def on_player_raise_taxes():
    result = game.decide(
        actor="player",
        action_name="raise taxes",
        effects=[
            ("high taxes", "public anger", "causes", 0.8),
            ("high taxes", "treasury full", "causes", 0.9),
        ],
    )
    
    # Show immediate effects to player
    show_notification("Taxes raised!")
    for effect in result.immediate:
        show_notification(f"  → {effect['source']} {effect['relation_type']} {effect['target']}")
    
    # Show predicted consequences (for player to see)
    for chain in result.chains:
        if chain["length"] > 1:  # Only show multi-step chains
            end = chain["steps"][-1]["target"]
            likelihood = chain["steps"][-1]["likelihood"]
            show_warning(f"⚠️ This may lead to: {end} ({likelihood:.0%} chance)")
    
    return result


# ═══════════════════════════════════════════════════════════════
# 3. DISPLAY CONSEQUENCES — Show ripple effects
# ═══════════════════════════════════════════════════════════════
def show_consequences_to_player(entity: str):
    chains = game.consequences(entity, depth=4)
    
    for chain in chains:
        path = " → ".join([step["target"] for step in chain["steps"]])
        likelihood = chain["steps"][-1]["likelihood"] if chain["steps"] else 0
        show_info(f"  {entity} → {path} ({likelihood:.0%})")


# ═══════════════════════════════════════════════════════════════
# 4. NPC RESPONSE — AI-driven NPC reactions
# ═══════════════════════════════════════════════════════════════
def npc_react_to_event(event: str):
    """NPC decides how to react based on causal knowledge."""
    
    # What does this event lead to?
    chains = game.consequences(event, depth=3)
    
    # NPC evaluates: "Is this bad for me?"
    bad_outcomes = ["rebellion", "civil war", "famine", "collapse"]
    for chain in chains:
        for step in chain["steps"]:
            if step["target"] in bad_outcomes:
                # NPC takes action to prevent
                return npc_preventive_action(step["target"])
    
    # No bad outcomes detected, NPC does nothing
    return None


def npc_preventive_action(bad_outcome: str):
    """NPC tries to prevent a bad outcome."""
    
    # Find what causes this bad outcome
    # (In a real game, you'd have a method to trace backward)
    
    # For now, NPC just warns the player
    show_npc_dialogue(
        npc="Advisor",
        text=f"Your Majesty, this path leads to {bad_outcome}! We must reconsider."
    )
    
    # Or NPC takes action
    result = game.decide(
        actor="advisor",
        action_name="reduce taxes",
        effects=[
            ("low taxes", "public calm", "causes", 0.7),
        ],
    )
    return result


# ═══════════════════════════════════════════════════════════════
# 5. DEEP REASONING — "Why did this happen?"
# ═══════════════════════════════════════════════════════════════
def explain_causality_to_player(cause: str, effect: str):
    """Show player the reasoning behind a causal relationship."""
    
    # Is this really a cause?
    result = game.is_cause(cause, effect)
    
    if result["is_cause"]:
        # Get narrative explanation
        explanation = game.why(cause, effect)
        show_info(f"📖 {explanation['narrative']}")
        
        # Show detailed checks (for advanced players)
        show_debug(f"  Certainty: {result['certainty']:.0%}")
        for check_name, check_result in result["checks"].items():
            show_debug(f"  {check_name}: {check_result}")
    else:
        show_info(f"❓ {cause} does not appear to cause {effect}")


# ═══════════════════════════════════════════════════════════════
# 6. GAME SAVE/LOAD
# ═══════════════════════════════════════════════════════════════
def save_game(slot: int):
    game.save(f"saves/slot{slot}.json")
    show_notification(f"Game saved to slot {slot}")


def load_game(slot: int):
    global game
    game = CausalGame.load(f"saves/slot{slot}.json")
    show_notification(f"Game loaded from slot {slot}")


# ═══════════════════════════════════════════════════════════════
# 7. RUN-TIME FEEDBACK — Adjust rules based on game events
# ═══════════════════════════════════════════════════════════════
def on_game_event(predicted: str, actual: str, matched: bool):
    """Tell engine if its prediction was right or wrong."""
    
    if not matched:
        # Engine predicted X, but Y happened
        # This will lower confidence of the rule
        game.feedback(
            source="high taxes",
            target=predicted,
            predicted=predicted,
            actual=actual,
            matched=False,
        )
        show_debug(f"Engine learned: {predicted} didn't happen, {actual} did instead")
```

**Key integration points**:
1. **Startup**: `CausalGame("rules.json")` — one-time init
2. **Player action**: `decide(actor, action, effects)` — returns immediate + chains
3. **Display**: Read `result.immediate` and `result.chains`
4. **NPC AI**: Use `consequences()` to evaluate, `decide()` to act
5. **Save/Load**: `save(path)` / `CausalGame.load(path)`
6. **Feedback**: `feedback()` to adjust rules based on game outcomes

---

## Quick Start

### With Database (Development - Connecting to Existing PostgreSQL)

**When to use**: You already have data in PostgreSQL (extracted entities, relations, knowledge graph) and want to test the engine against real data, then export a Rule Pack for runtime use.

**Step 1: Connect to PostgreSQL**

```python
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.storage import PostgreSQLStorage

# Option A: Connection URL (recommended)
storage = PostgreSQLStorage("postgresql://postgres:causal_password@localhost:5432/causal_db")

# Option B: Separate parameters
storage = PostgreSQLStorage(
    host="localhost",
    port=5432,
    database="causal_db",
    user="postgres",
    password="causal_password"
)

# Option C: Environment variable
import os
storage = PostgreSQLStorage(os.environ.get("DATABASE_URL"))

storage.initialize()
```

**Step 2: Verify data exists**

```python
engine = CausalEngine(storage)

# Check overall stats
stats = engine.get_stats()
print(stats)
# Expected output: { "entities": 18000+, "relations": ..., ... }

# Search for specific entities
results = engine.search_entities("暴政")
print(f"Found {len(results)} entities matching '暴政'")

# Check a specific relation
rel = engine.find_entity_relation("暴政", "民变", "causes")
print(rel)  # Should show confidence, metadata, etc.

# List high-confidence rules
rules = engine.list_rules(min_confidence=0.8, limit=10)
for r in rules:
    print(f"{r['source']} -> {r['target']} ({r['relation_type']}, conf={r['confidence']})")
```

**Step 3: Enable KG Reasoner (optional, for chain tracing)**

```python
# KG Reasoner enables: trace_chain, find_chain_between, discover_relations
engine.enable_kg_reasoner()

# Trace a causal chain forward
chains = engine.trace_chain("提高税收", direction="forward", max_depth=4)
for chain in chains:
    print(f"Chain: {chain['start']} -> {chain['end']} (depth={chain['length']})")
    for link in chain.get("links", []):
        print(f"  {link['source']} --[{link['type']}]--> {link['target']}")
```

**Step 4: Test reasoning with real data**

```python
from generic_causal_architecture.action_models import Action, ActionRelation

# Simulate a game action
action = Action(
    name="player_raises_taxes",
    relations=[
        ActionRelation(
            source="提高税收",
            target="民众不满",
            relation_type="causes",
            confidence=0.85
        )
    ]
)
result = engine.inject_action(action)
print(f"Added {result.relations_added} relations")
print(f"Predicted {len(result.consequence_chains)} consequence chains")

# Validate a rule
from generic_causal_architecture.protocol import CandidateRule
rule = CandidateRule(
    source="暴政",
    target="民变",
    relation_type="causes",
    confidence=0.9
)
validation = engine.validate_rule(rule)
print(f"Valid: {validation.is_valid}, Conflicts: {validation.conflicts}")
```

**Step 5: Export Rule Pack for runtime**

```bash
# CLI export (recommended)
python scripts/export_rules.py -o game_rules.json --pretty

# With filters
python scripts/export_rules.py -o game_rules.json --min-confidence 0.7
python scripts/export_rules.py -o game_rules.json --filter "暴政,民变,仁政"
python scripts/export_rules.py -o game_rules.json --include-meta-patterns
```

```python
# Or export programmatically from MemoryStorage after loading
from generic_causal_architecture.storage import MemoryStorage

mem_storage = MemoryStorage()
mem_storage.initialize()
mem_storage.load_rules("game_rules.json")

# Use in game...
engine = CausalEngine(mem_storage)

# Save game state (includes any new rules from gameplay)
mem_storage.export_rules("save_slot_1.json")
```

**Database schema** (for reference, managed by the engine):

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `unified_entities` | Canonical entity names | `id`, `canonical_name`, `entity_type`, `description` |
| `entity_relations` | Causal relations between entities | `source_entity_id`, `target_entity_id`, `relation_type`, `confidence`, `metadata` (JSONB) |
| `events` | Raw event data | `id`, `event_data` (JSONB), `timestamp` |
| `relations` | Raw relations | `id`, `source`, `target`, `relation_type`, `confidence` |
| `knowledge` | Knowledge graph entries | `id`, `content` (JSONB), `category` |

### Without Database (Development / Testing / Demo)

```python
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.storage import MemoryStorage

storage = MemoryStorage()
storage.initialize()

engine = CausalEngine(storage)
# All features work: inject_action, validate_rule, feedback, meta-patterns
# No database required!
```

### Rule Packs (Export / Import)

Export causal rules from PostgreSQL to a portable JSON file, then load into MemoryStorage at runtime. **This is how games use the engine** — no database needed at runtime.

**Export (development time, needs PostgreSQL):**
```bash
# Export all rules
python scripts/export_rules.py -o game_rules.json

# Export only high-confidence rules
python scripts/export_rules.py -o game_rules.json --min-confidence 0.7

# Filter by keywords + include meta-patterns
python scripts/export_rules.py -o game_rules.json --filter "仁政,暴政" --include-meta-patterns --pretty
```

**Load (runtime, no database needed):**
```python
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.storage import MemoryStorage

storage = MemoryStorage()
storage.initialize()

# Load rule pack exported from PostgreSQL
stats = storage.load_rules("game_rules.json")
print(f"Loaded {stats['entities']} entities, {stats['relations']} relations")

engine = CausalEngine(storage)
# Now engine has all your causal rules — ready to reason!
```

**Save runtime changes (optional):**
```python
# Player actions created new rules during the game? Save them:
storage.export_rules("game_rules_updated.json")
```

**Rule Pack JSON format:**
```json
{
  "version": "1.0",
  "exported_at": "2026-04-05T12:00:00",
  "source": "postgresql",
  "stats": { "entities": 150, "relations": 300, "meta_patterns": 8 },
  "entities": [
    { "name": "提高税收", "type": "policy", "description": "" }
  ],
  "relations": [
    {
      "source": "提高税收",
      "target": "民众不满",
      "relation_type": "causes",
      "confidence": 0.82,
      "conditions": { "catalysts": ["天灾"], "inhibitors": ["仁政"] }
    }
  ],
  "meta_patterns": [...]
}
```

### LLM Modes (Local / Cloud / Hybrid)

LLM is only needed for `discover_rules` and `match_meta_patterns_semantic`. All other features work without LLM.

**Mode A: No LLM (default)**
```python
engine = CausalEngine(storage)
# inject_action, validate_rule, search, find_entity_relation, etc. all work
# discover_rules will fail — that's fine for most game scenarios
```

**Mode B: Local model (free, offline)**
```python
from generic_causal_architecture.llm import create_llm_provider

llm = create_llm_provider({"provider": "local", "model": "qwen2.5:7b"})
engine = CausalEngine(storage)
engine.get_rule_discovery(llm_provider=llm)
# Prerequisites: install Ollama (https://ollama.ai), then: ollama pull qwen2.5:7b
```

**Mode C: Cloud API**
```python
llm = create_llm_provider({"provider": "openai", "api_key": "sk-...", "model": "gpt-4"})
engine = CausalEngine(storage)
engine.get_rule_discovery(llm_provider=llm)
```

**Mode D: Hybrid (recommended for games)**
```python
llm = create_llm_provider({
    "provider": "hybrid",
    "primary": {"provider": "openai", "api_key": "sk-...", "model": "gpt-4"},
    "fallback": {"provider": "local", "model": "qwen2.5:7b"}
})
engine = CausalEngine(storage)
engine.get_rule_discovery(llm_provider=llm)
# Tries cloud first; if network/API fails, falls back to local Ollama automatically
```

| Mode | Cost | Offline | Quality | Latency |
|------|------|---------|---------|---------|
| No LLM | Free | ✅ | N/A | 0ms |
| Local | Free | ✅ | Medium | ~100ms |
| Cloud | Paid | ❌ | High | ~1-3s |
| Hybrid | Low | ✅ (degraded) | High→Medium | ~100ms-3s |

## Protocol (Unified Data Models)

All engine-application communication uses `protocol.py` models. These are the single source of truth for input/output contracts.

**Controlled vocabularies (enums):**

| Enum | Values | Usage |
|------|--------|-------|
| `RelationType` | `causes`, `enables`, `prevents`, `correlates` | Relation type constraint |
| `RuleLevel` | `A` (≥0.8), `B` (≥0.5), `C` (≥0.3) | Rule confidence tier |

**Input/output models:**

| Model | Purpose | Key fields |
|-------|---------|------------|
| `Relation` | One causal edge | source, target, relation_type, confidence, **conditions** (catalysts/inhibitors) |
| `ActionRequest` | Action injection input | action_name, relations, actor, metadata, trace_depth |
| `Chain` / `ChainLink` | Causal chain output | trigger, steps, total_confidence |
| `ActionResult` | Action injection result | action_name, entities_affected, chains, immediate_effects |
| `CandidateRule` | Discovered rule candidate | source, target, relation_type, confidence, reasoning, catalysts, inhibitors, level |
| `ValidationResult` | Rule validation output | is_valid, is_duplicate, conflicts, recommended_level |
| `DiscoverRequest` | Rule discovery input | context, world_state, existing_rules_hint, max_candidates |
| `DiscoverResult` | Rule discovery output | candidates, validated, committed, skipped_duplicates, conflicts_found |
| `FeedbackRequest` | Runtime feedback input | rule_source, rule_target, predicted_outcome, actual_outcome, match |

**All models have `to_dict()` for JSON serialization.**

**Validation:** `Relation` auto-validates relation_type (must be one of 4 values) and confidence (0.0-1.0). Invalid values raise `ValueError`.

## Core Classes

### CausalEngine

Main entry point. Wraps storage + KG reasoner + LLM orchestrator.

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `enable_kg_reasoner` | `() -> dict` | `{"nodes": int, "edges": int}` | Load entity graph into memory. **Requires PostgreSQLStorage**. Must call before chain methods. |
| `trace_chain` | `(entity_name: str, direction="forward", max_depth=6) -> list[dict]` | chains | Trace causal chains from/to entity. direction: "forward" or "backward". **Requires KG reasoner**. |
| `find_chain_between` | `(source_name: str, target_name: str, max_depth=6) -> list[dict]` | chains | Find chains connecting two concepts. **Requires KG reasoner**. |
| `discover_relations` | `(min_confidence=0.50, max_length=3) -> list[dict]` | inferred relations | Discover implicit transitive relations (A->B, B->C => A->C). **Requires KG reasoner**. |
| `persist_discoveries` | `(min_confidence=0.50, max_length=3) -> dict` | `{"persisted": int, "total": int}` | Discover + save to DB. **Requires KG reasoner**. |
| `inject_action` | `(action: Action, trace_depth=4) -> ActionResult` | ActionResult | Inject action + relations, persist to KG, trace consequences. Works with any storage. Chain tracing requires KG reasoner (PostgreSQL only). |
| `get_rule_discovery` | `(llm_provider=None) -> RuleDiscovery` | RuleDiscovery | Get/create rule discovery module. |
| `discover_rules` | `async (request: DiscoverRequest) -> DiscoverResult` | DiscoverResult | LLM-based rule discovery. Requires LLM provider. |
| `validate_rule` | `(rule: CandidateRule) -> ValidationResult` | ValidationResult | Validate candidate rule (dedup + conflict check). |
| `adjust_confidence` | `(source, target, relation_type, delta) -> bool` | bool | Adjust existing rule confidence. |
| `process_feedback` | `(feedback: FeedbackRequest) -> dict` | dict | Process runtime feedback. Auto-adjusts confidence. |
| `get_stats` | `() -> dict` | stats | Engine statistics. |
| `list_meta_patterns` | `(min_generality="") -> list[dict]` | patterns | List meta-patterns, optionally filtered by generality. |
| `add_meta_pattern` | `(pattern: MetaPattern) -> bool` | bool | Add new meta-pattern. |
| `match_meta_patterns` | `(context: str, top_k=3, min_score=0.1) -> list[dict]` | matches | Keyword-based meta-pattern matching (no LLM). |
| `match_meta_patterns_semantic` | `async (context: str, top_k=3) -> list[dict]` | matches | LLM-based semantic meta-pattern matching. |

**Chain dict structure:**
```python
{
    "start": "entity_name",
    "end": "entity_name",
    "confidence": 0.85,
    "length": 3,
    "links": [
        {"source": "A", "target": "B", "type": "causes", "confidence": 0.9},
        {"source": "B", "target": "C", "type": "enables", "confidence": 0.8}
    ]
}
```

**Inferred relation structure:**
```python
{
    "source": "A",
    "target": "C",
    "relation_type": "causes",
    "confidence": 0.73,
    "chain_length": 2,
    "evidence_chain": ["A->B", "B->C"],
    "cross_text": True  # spans multiple source texts
}
```

**ActionResult structure** (via `to_dict()`):
```python
{
    "action_name": "increase taxes",
    "entities_affected": ["提高税收", "民众不满"],
    "relations_added": 2,
    "chains_found": 5,
    "immediate_effects": [
        {"source": "提高税收", "target": "民众不满", "relation_type": "causes", "confidence": 0.82, "status": "new"}
    ],
    "downstream_effects": [
        {"trigger": "民众不满 → ...", "end": "民变", "length": 2, "confidence": 0.68, "path": "民众不满→社会动荡→民变"}
    ],
    "chains": [
        {
            "trigger": "提高税收 → 民众不满",
            "steps": [...],
            "total_confidence": 0.68,
            "length": 3
        }
    ]
}
```

> **Note**: `ActionResult` has two sets of field names. The Python object uses `consequence_chains` / `downstream_effects`, but `to_dict()` returns `chains` / `chains_found`. AI agents should use `to_dict()` for JSON output.

### PostgreSQLStorage

Database storage. Requires PostgreSQL with Apache AGE + pgvector extensions.

```python
storage = PostgreSQLStorage("postgresql://user:pass@host:5432/dbname")
storage.initialize()
```

Key methods: `add_event`, `add_relation`, `get_event`, `query_events`, `execute_sql`.

Entity-level methods (also in StorageInterface): `ensure_entity`, `add_entity_relation`, `find_entity_relation`, `update_relation_confidence`, `find_conflicting_relations`, `search_entity_relations`.

### KnowledgeGraphReasoner (kg_reasoner)

Low-level chain reasoning. Usually accessed via CausalEngine, but can be used directly:

```python
from generic_causal_architecture.core.kg_reasoner import KnowledgeGraphReasoner

reasoner = KnowledgeGraphReasoner(storage)
reasoner.load_graph()  # loads unified_entities + entity_relations

chains = reasoner.trace_forward("格物", max_depth=5)
chains = reasoner.trace_backward("格物", max_depth=5)
chains = reasoner.trace_between("格物", "治国", max_depth=6)
inferred = reasoner.discover_transitive(min_confidence=0.5, max_length=3)
reasoner.persist_discoveries(min_confidence=0.5, max_length=3)
```

**Transitivity rules:**
- `causes` + `causes` => `causes` (propagates)
- `enables` + `enables` => `enables` (propagates)
- `correlates` + anything => blocked (no transitivity)
- `prevents` + `causes` => `prevents` (inverts)
- `prevents` + `enables` => `prevents` (inverts)

**Confidence decay:** `conf = product(link.conf) * 0.92^(depth-1)`, capped at 0.95.

### RuleDiscovery

Rule discovery and feedback module. Usually accessed via CausalEngine, but can be used directly:

```python
from generic_causal_architecture import RuleDiscovery, DiscoverRequest, CandidateRule, FeedbackRequest

discovery = RuleDiscovery(engine, llm_provider=my_llm)

# Discover new rules from context (async, requires LLM)
result = await discovery.discover_rules(DiscoverRequest(
    context="皇帝提高南方三省税收三倍",
    world_state={"国库": "空虚", "民怨": "高"},
    max_candidates=5,
))
# result.committed, result.skipped_duplicates, result.conflicts_found

# Validate a single rule (sync, no LLM needed)
validation = discovery.validate_rule(CandidateRule(
    source="提高税收", target="民变",
    relation_type="causes", confidence=0.7,
))
# validation.is_valid, validation.is_duplicate, validation.conflicts

# Adjust confidence
discovery.adjust_confidence("提高税收", "民变", "causes", delta=-0.05)

# Process runtime feedback
discovery.process_feedback(FeedbackRequest(
    rule_source="提高税收", rule_target="民变",
    rule_relation_type="causes",
    predicted_outcome="民变", actual_outcome="民众忍让",
    match=False,
))
```

### Meta-Patterns (Fallback Reasoning)

When event-level rules don't match, the engine falls back to abstract meta-patterns (e.g., "resource exhaustion → collapse"). Built-in 8 seed patterns covering common causal archetypes.

```python
# List all meta-patterns
patterns = engine.list_meta_patterns(min_generality="high")

# Keyword-based matching (fast, no LLM)
matches = engine.match_meta_patterns("国库资源耗尽，民众反抗", top_k=3)
for m in matches:
    print(f"{m['pattern']['name']} (score={m['match_score']})")
    # e.g., "资源耗尽崩溃" (score=0.33)

# Semantic matching (slower, needs LLM)
matches = await engine.match_meta_patterns_semantic(context, top_k=3)

# Add custom meta-pattern
from generic_causal_architecture import MetaPattern
engine.add_meta_pattern(MetaPattern(
    name="技术颠覆",
    abstract_logic="新技术出现 → 旧技术淘汰 → 行业格局重塑",
    mechanism="新技术性能超越旧技术临界点",
    generality="high",
    confidence=0.80,
    keywords=["技术", "颠覆", "淘汰", "创新"],
))
```

### Conditional Rules

Rules can have conditions (catalysts and inhibitors) that determine when they apply. The application layer provides world state, the engine checks conditions.

```python
from generic_causal_architecture import Relation

# Rule with conditions
rule = Relation(
    source="外敌入侵", target="征兵动员",
    relation_type="causes", confidence=0.85,
    conditions={
        "catalysts": ["战争状态"],   # at least one must be present
        "inhibitors": ["和平条约"],  # none must be present
    },
)

# Check conditions against world state
rule.matches_conditions({"战争状态": True})     # True
rule.matches_conditions({"和平条约": True})     # False (inhibitor present)
rule.matches_conditions({})                     # False (no catalyst)

# Conditions are stored in metadata when injected via ActionRelation
from generic_causal_architecture import Action, ActionRelation
action = Action(
    name="declare_war",
    relations=[
        ActionRelation(
            source="外敌入侵", target="征兵动员",
            relation_type="causes", confidence=0.85,
            conditions={"catalysts": ["战争状态"], "inhibitors": ["和平条约"]},
        )
    ],
)
engine.inject_action(action)
```

### MultiAgentSimulator

Multi-agent causal simulation with 5 strategies.

```python
from generic_causal_architecture.simulation.multi_agent_simulator import MultiAgentSimulator

sim = MultiAgentSimulator(storage, num_agents=5)
sim.build_world_from_kg()
sim.create_agents()
result = sim.simulate_sync(steps=8)
# result: SimulationResult with emergence_patterns, consensus_findings, confidence
```

Agent strategies: `analyst`, `explorer`, `skeptic`, `synthesizer`, `predictor`.

## LLM Provider

**Import**: `from generic_causal_architecture.llm import create_llm_provider`

Unified LLM interface. Supports OpenAI, Claude, Ollama (local), and Hybrid (cloud + local fallback).

### create_llm_provider() — Factory Function

```python
llm = create_llm_provider(config: Dict[str, Any])
# Returns: LLMProvider instance
```

**Config options:**

| Provider | Required fields | Optional fields |
|----------|----------------|-----------------|
| `"openai"` | `api_key` | `model` (default "gpt-4"), `base_url`, `temperature` (0.7), `max_tokens` (2000) |
| `"claude"` | `api_key` | `model` (default "claude-3-sonnet-20240229"), `temperature`, `max_tokens` |
| `"ollama"` or `"local"` | — | `model` (default "qwen2.5:7b"), `base_url` (default "http://localhost:11434"), `timeout` (120) |
| `"hybrid"` | `primary` (config dict), `fallback` (config dict) | `max_retries` (1), `retry_delay` (0), `fallback_on_timeout` (True), `fallback_on_error` (True) |

**Examples:**
```python
# OpenAI
llm = create_llm_provider({"provider": "openai", "api_key": "sk-...", "model": "gpt-4"})

# Local (Ollama, free, offline)
llm = create_llm_provider({"provider": "local", "model": "qwen2.5:7b"})

# Hybrid (cloud first, fallback to local)
llm = create_llm_provider({
    "provider": "hybrid",
    "primary": {"provider": "openai", "api_key": "sk-...", "model": "gpt-4"},
    "fallback": {"provider": "local", "model": "qwen2.5:7b"},
})
```

### LLMProvider Methods

```python
# Async chat (multi-turn)
response = await llm.chat(
    messages=[                       # List[Dict[str, str]]
        {"role": "system", "content": "You are..."},
        {"role": "user", "content": "..."},
    ],
)
# Returns: str — the AI reply text

# Async complete (single prompt)
response = await llm.complete(
    prompt="Analyze causality:",    # str
)
# Returns: str

# Usage tracking
usage = llm.get_usage()
# Returns: Dict
# {
#   "prompt_tokens": int,
#   "completion_tokens": int,
#   "total_tokens": int,
#   "cost_usd": float,
#   "request_count": int,
#   "avg_latency_sec": float,
# }

llm.reset_usage()  # Reset counters
```

### Convenience Functions

```python
from generic_causal_architecture.llm import (
    get_openai_provider,     # (api_key, model, **kwargs)
    get_claude_provider,     # (api_key, model, **kwargs)
    get_ollama_provider,     # (model, base_url, **kwargs)
    get_local_provider,      # (model, base_url, **kwargs)
    get_hybrid_provider,     # (primary_config, fallback_config, **kwargs)
)
```

---

## Storage (Detailed API)

Three storage backends all implement `StorageInterface`. Use the one that fits your scenario:

| Backend | Import | Persistence | Use case |
|---------|--------|-------------|----------|
| `MemoryStorage` | `from generic_causal_architecture.storage import MemoryStorage` | Manual (pickle/JSON) | Games, tests, dev |
| `SQLiteStorage` | `from generic_causal_architecture.storage import SQLiteStorage` | Auto (SQLite file) | Small apps, offline |
| `PostgreSQLStorage` | `from generic_causal_architecture.storage import PostgreSQLStorage` | Auto (PostgreSQL + AGE) | Production, KG |

### MemoryStorage — Extra Methods

In addition to all `StorageInterface` methods, `MemoryStorage` has:

```python
storage = MemoryStorage(
    auto_save=False,                 # bool, auto-save on each write
    save_path="data/memory_storage.pkl",  # str, default pickle path
)

# Save/load pickle (full state)
filepath = storage.save("data/backup.pkl")    # Returns: str (filepath written to)
ok = storage.load("data/backup.pkl")          # Returns: bool

# Save/load JSON rule pack (for game saves / rule export)
result = storage.load_rules("data/rules.json")   # Returns: Dict with counts
filepath = storage.export_rules("data/rules.json", pretty=True)  # Returns: str
```

#### load_rules()

```python
result = storage.load_rules(
    filepath="data/rules.json",      # str - path to rule pack JSON
)
# Returns: Dict[str, Any]
# {"entities": int, "relations": int, "meta_patterns": int}

# Raises FileNotFoundError if file doesn't exist
# Warns but continues if version is unknown
```

#### export_rules()

```python
filepath = storage.export_rules(
    filepath="data/rules.json",      # str - output path
    pretty=True,                     # bool, default True - pretty-print JSON
)
# Returns: str (the filepath written to)

# Exports all entities, relations, and meta_patterns
# Inverse of load_rules()
```

**Rule Pack JSON format** (used by `load_rules` / `export_rules`):
```json
{
    "version": "1.0",
    "metadata": {"source": "...", "created_at": "..."},
    "rules": [
        {
            "source": "high taxes",
            "target": "rebellion",
            "relation_type": "causes",
            "confidence": 0.85,
            "conditions": {"catalysts": [], "inhibitors": []},
            "evidence": [],
            "metadata": {}
        }
    ]
}
```

### StorageInterface — Entity-Level Methods

These are the methods used by CausalEngine and Game SDK internally:

```python
# Create/get entity (idempotent)
entity_id = storage.ensure_entity(
    name="rebellion",               # str
    entity_type="action_entity",    # str, default "action_entity"
)
# Returns: str (entity ID)

# Add relation between entities
ok = storage.add_entity_relation(
    source_name="high taxes",        # str
    target_name="rebellion",         # str
    relation_type="causes",          # str
    confidence=0.85,                # float (0.0-1.0)
    conditions=None,                # Optional[Dict] with catalysts/inhibitors
)
# Returns: bool

# Find a specific relation
found = storage.find_entity_relation(
    source_name="high taxes",        # str
    target_name="rebellion",         # str
    relation_type="causes",          # str, default "causes"
)
# Returns: Optional[Dict] — {"source": ..., "target": ..., "relation_type": ..., "confidence": ...}
#          or None if not found

# Update confidence
ok = storage.update_relation_confidence(
    source_name="high taxes",        # str
    target_name="rebellion",         # str
    relation_type="causes",          # str
    delta=-0.1,                     # float (-1.0 to +1.0)
)
# Returns: bool

# Find conflicting relations
conflicts = storage.find_conflicting_relations(
    source_name="trade",             # str
    target_name="prosperity",        # str
)
# Returns: List[Dict] — relations that conflict

# Search by keyword
results = storage.search_entity_relations(
    keyword="rebellion",            # str
    limit=20,                       # int, default 20
)
# Returns: List[Dict]
```

### StorageInterface — Event-Level Methods

```python
# Add event
ok = storage.add_event(EventData(
    id="e1",                        # str, unique ID
    name="武昌起义",                  # str
    timestamp=-1911,                # Any (int year, or dict with year/month/day)
    event_type="military",          # Optional[str]
    description="...",              # Optional[str]
    metadata={},                    # Optional[Dict]
))
# Returns: bool

# Get event
event = storage.get_event("e1")     # Returns: Optional[EventData]

# Query events
events = storage.query_events_by_type("military")  # Returns: List[EventData]
events = storage.query_events_by_time(-500, 500)   # Returns: List[EventData]

# Statistics
count = storage.get_event_count()    # Returns: int
count = storage.get_relation_count() # Returns: int
stats = storage.get_statistics()     # Returns: Dict
```

### StorageInterface — Knowledge-Level Methods

```python
# Add knowledge record
ok = storage.add_knowledge(knowledge_obj)
# knowledge_obj fields: id, name, knowledge_type, knowledge_json, embedding

# Get/update/delete
k = storage.get_knowledge("k1")     # Returns: Optional[Any]
ok = storage.update_knowledge(k)     # Returns: bool
ok = storage.delete_knowledge("k1")  # Returns: bool

# Query by type
items = storage.get_knowledge_by_type("causal_rule")  # Returns: List[Any]
count = storage.get_knowledge_count()                  # Returns: int
stats = storage.get_knowledge_statistics()              # Returns: Dict
```

---

## LancetMethod (Task Decomposition & Cost Control)

**Import**: `from generic_causal_architecture import LancetMethod`

4-layer task decomposition engine. Routes tasks to cheapest solution that works.

### Architecture

```
L1 (Rule)     → Regex, keyword match, temporal check     ($0, <1ms)
L2 (Stat)     → Similarity, co-occurrence                 ($0, <10ms)
L3 (Symbolic) → Logic reasoning, causal chain             ($0, <100ms)
L4 (LLM)      → GPT-4 / Claude / local model              ($0.01-0.10, 1-3s)
```

### Constructor & Setup

```python
from generic_causal_architecture.methods import LancetMethod
from generic_causal_architecture.methods.lancet_method import LayerConfig

config = LayerConfig(
    l1_enabled=True,                # bool
    l2_enabled=True,                # bool
    l3_enabled=True,                # bool
    l4_enabled=True,                # bool
    l4_budget_per_request=1.0,      # float (USD)
    l4_daily_budget=100.0,          # float (USD)
)
lancet = LancetMethod(config)

lancet.set_llm_client(llm_provider)  # Required for L4 tasks
```

### Key Methods

```python
# Decompose complex task into subtasks
subtasks = lancet.decompose_task({
    'type': 'causal_inference',     # str: causal_inference / entity / relation / temporal / evidence
    'description': '...',           # str
    'events': [event1, event2],     # Optional list
})
# Returns: List[SubTask]
# Each SubTask: {id, type, description, features, dependencies, solution, result, quality_score}

# Select optimal solution for a subtask
solution_type, layer = lancet.select_solution(task_features)
# Returns: Tuple[SolutionType, LayerLevel]
# SolutionType: RULE_BASED / CODE_OPTIMIZED / LLM_BASED / HYBRID
# LayerLevel: L1_RULE / L2_STATISTICAL / L3_SYMBOLIC / L4_LLM

# Execute a subtask
result = lancet.execute_subtask(subtask, llm_client=None)
# Returns: Any (result depends on task type)

# Quality evaluation
score = lancet._evaluate_result(subtask, result)
# Returns: float (0.0-1.0)

# Cost tracking
stats = lancet.get_cost_stats()
# Returns: Dict {"daily_cost": float, "request_count": int, "avg_cost": float}
lancet.reset_daily_cost()

# Register custom rules/methods
lancet.register_rule("my_rule", func)                    # func(context: Dict) -> Dict
lancet.register_statistical_method("my_stat", func)      # func(context: Dict) -> float
lancet.register_symbolic_reasoner("my_reasoner", func)   # func(context: Dict) -> Dict
```

---

## IterativeWorkflow (Self-Improving Pipeline)

**Import**: `from generic_causal_architecture import IterativeWorkflow`

Runs LancetMethod in iterative loops with automatic quality improvement.

### Constructor

```python
from generic_causal_architecture import IterativeWorkflow, LancetMethod

workflow = IterativeWorkflow(
    causal_engine=engine,           # CausalEngine instance
    lancet_method=lancet,           # LancetMethod instance
)
```

### Key Methods

```python
# Single iteration
metrics = workflow.run_iteration(
    data=...,                       # Any - input data
    max_issues=5,                   # int, default 5
    min_quality=0.7,               # float, default 0.7
)
# Returns: IterationMetrics
# {iteration, issues_found, improvements_applied, quality_before, quality_after, cost}

# Multi-iteration (auto-stops when quality plateaus)
results = workflow.run_multi_iteration(
    data=...,
    max_iterations=5,               # int
    quality_threshold=0.8,          # float - stop if quality >= this
    max_cost=10.0,                 # float (USD) - stop if cost exceeds
)
# Returns: List[IterationMetrics]

# History & trends
history = workflow.get_iteration_history()    # Returns: List[IterationMetrics]
trend = workflow.get_quality_trend()          # Returns: str ("improving" / "stable" / "declining")
cost_trend = workflow.get_cost_trend()        # Returns: str
```

---

## HistoryAdapter (Historical Domain)

**Import**: `from generic_causal_architecture import HistoryAdapter`

Domain adapter for historical causal analysis. Parses Chinese historical text, evaluates evidence quality, infers causality.

### Constructor & Setup

```python
from generic_causal_architecture import HistoryAdapter
from generic_causal_architecture.adapters import HistoryAdapter

adapter = HistoryAdapter(storage=my_storage)   # StorageInterface, optional

# Connect to engine + methodology
adapter.set_causal_engine(engine)              # CausalEngine
adapter.set_methodology(lancet, workflow)      # LancetMethod, IterativeWorkflow
```

### Key Methods

```python
# Parse historical text → structured events
events = adapter.parse_historical_text(
    text="武昌起义爆发于1911年10月10日...",  # str
    source="近代史研究",                    # Optional[str] - evidence source name
)
# Returns: List[HistoricalEvent]
# HistoricalEvent fields: id, name, timestamp, period, event_type,
#   participants, location, description, evidence_level, evidence_quality, source

# Infer causality between two events
result = adapter.infer_historical_causality(event_a, event_b)
# Returns: CausalAnalysisResult
# {
#   "has_causality": bool,
#   "confidence": float,
#   "evidence_chain": str,
#   "reasoning": str,
#   "historical_context": str,
#   "limitations": List[str],
#   "methodology": str,
# }

# Extract entities from text
entities = adapter.extract_historical_entities("秦始皇统一六国")
# Returns: List[HistoricalEntity]
# Each: {name, entity_type, period, description, confidence}
# entity_type: person / location / title / event / concept

# Validate an event
valid, errors = adapter.validate_event(event)
# Returns: Tuple[bool, List[str]]

# Merge duplicate events
merged = adapter.merge_events([event1, event2])
# Returns: Optional[HistoricalEvent]

# Convert HistoricalEvent → EventData (for storage)
event_data = event.to_event_data()
# Returns: EventData
```

**Enums:**

| Enum | Values |
|------|--------|
| `HistoricalPeriod` | `ANCIENT` (pre-1840), `MODERN` (1840-1919), `CONTEMPORARY` (1919-1949), `POST_1949` |
| `EvidenceLevel` | `PRIMARY`, `SECONDARY`, `TERTIARY`, `UNCERTAIN` |
| `EventType` | `POLITICAL`, `MILITARY`, `ECONOMIC`, `CULTURAL`, `SOCIAL`, `DIPLOMATIC`, `NATURAL` |

---

## CausalGraph (Graph Analysis)

**Import**: `from generic_causal_architecture.graph import CausalGraph`

Low-level graph analysis. Builds a networkx DiGraph from storage and provides path/pattern analysis.

### Constructor

```python
from generic_causal_architecture.graph import CausalGraph

graph = CausalGraph(storage)    # StorageInterface instance
graph.initialize()              # Load events + relations from storage
```

### Key Methods

```python
# Find all paths between two events
paths = graph.find_causal_chains(
    source_id="e1",              # str - event ID
    target_id="e2",              # str - event ID
    max_depth=5,                 # int
)
# Returns: List[List[str]] - list of event ID paths

# Find common causes of two events
common_causes = graph.find_common_causes("e1", "e2")
# Returns: List[str] - event IDs of shared ancestors

# Find common effects
common_effects = graph.find_common_effects("e1", "e2")
# Returns: List[str] - event IDs of shared descendants

# Identify causal patterns around an event
patterns = graph.identify_causal_patterns("e1")
# Returns: List[CausalPatternMatch]
# Each: {pattern_type, events, confidence, description}
# Pattern types: direct_cause, chain, common_cause, confounder, mediator

# Graph statistics
stats = graph.get_graph_statistics()
# Returns: GraphStatistics {node_count, edge_count, avg_degree, density, ...}

# Extract subgraph
sub = graph.extract_subgraph(
    event_ids=["e1", "e2", "e3"],  # List[str]
    max_depth=2,                    # int
)
# Returns: CausalGraph (new instance with subset)
```

---

## REST API

Run with: `python scripts/query_api.py` or `causal-api`

Environment: `DATABASE_URL`, `API_PORT` (default 8080), `SILICONFLOW_KEY`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/search?q=keyword&limit=10` | Full-text search knowledge |
| GET | `/api/semantic_search?q=text&limit=10` | Vector similarity search (needs SILICONFLOW_KEY) |
| GET | `/api/knowledge/{id}` | Get single knowledge record |
| GET | `/api/causal_chain/{knowledge_id}` | Get causal chain for knowledge |
| GET | `/api/random_chain` | Random causal chain |
| GET | `/api/entity/search?q=name&limit=20` | Search entities by name |
| GET | `/api/chain/forward?entity=name&depth=6` | Forward causal chains |
| GET | `/api/chain/backward?entity=name&depth=6` | Backward causal chains |
| GET | `/api/chain/between?source=A&target=B&depth=6` | Chains between two entities |
| GET | `/api/discover?min_confidence=0.5&max_length=3` | Discover transitive relations |
| GET | `/api/entity/{entity_id}` | Entity detail with forward/backward relations |
| GET | `/api/stats` | System stats (DB + KG + engine) |
| GET | `/api/simulate?steps=8` | Run multi-agent simulation |
| POST | `/api/action/inject` | Inject action + predict consequences |
| POST | `/api/rules/discover` | Discover new causal rules (needs LLM) |
| POST | `/api/rules/validate` | Validate candidate rule (dedup + conflict) |
| POST | `/api/rules/feedback` | Runtime feedback (prediction match/mismatch) |
| POST | `/api/rules/adjust_confidence` | Adjust rule confidence |

**POST body examples:**

`POST /api/action/inject`
```json
{
    "name": "increase taxes",
    "relations": [
        {"source": "提高税收", "target": "民众不满", "relation_type": "causes", "confidence": 0.82}
    ],
    "actor": "emperor",
    "trace_depth": 4
}
```

`POST /api/rules/discover`
```json
{
    "context": "皇帝提高南方三省税收三倍，民众怨声载道",
    "world_state": {"国库": "空虚", "民怨": "高"},
    "max_candidates": 5
}
```

`POST /api/rules/validate`
```json
{
    "source": "提高税收",
    "target": "民变",
    "relation_type": "causes",
    "confidence": 0.7
}
```

`POST /api/rules/feedback`
```json
{
    "rule_source": "提高税收",
    "rule_target": "民变",
    "rule_relation_type": "causes",
    "predicted_outcome": "民变",
    "actual_outcome": "民众忍让",
    "match": false
}
```

## Database Tables

| Table | Purpose | Key columns |
|-------|---------|-------------|
| `events` | Raw events | id, name, event_type, timestamp_json, description |
| `relations` | Event relations | id, source_id, target_id, relation_type, confidence |
| `knowledge` | Extracted knowledge | id, name, knowledge_type, knowledge_json, embedding (vector 1024) |
| `unified_entities` | Aligned entities | id, canonical_name, knowledge_count, traditions, sources |
| `entity_relations` | Entity causal relations | source_entity_id, target_entity_id, relation_type, confidence, is_inferred |

Relation types: `causes`, `enables`, `correlates`, `prevents`

## Common Patterns

```python
# Pattern 1: Explore what an entity causes
chains = engine.trace_chain("仁政", direction="forward", max_depth=4)

# Pattern 2: Find what leads to an outcome
chains = engine.trace_chain("亡国", direction="backward", max_depth=4)

# Pattern 3: Connect two concepts
chains = engine.find_chain_between("修身", "治国", max_depth=6)

# Pattern 4: Discover hidden relations
new_relations = engine.discover_relations(min_confidence=0.6, max_length=3)
result = engine.persist_discoveries(min_confidence=0.6, max_length=3)

# Pattern 5: Inject action and predict consequences
from generic_causal_architecture import Action, ActionRelation
action = Action(
    name="raise southern taxes",
    relations=[
        ActionRelation(source="提高税收", target="民众不满", relation_type="causes", confidence=0.82),
    ]
)
result = engine.inject_action(action, trace_depth=4)
# result.immediate_effects, result.downstream_effects, result.chains

# Pattern 6: Rule discovery (async, needs LLM)
from generic_causal_architecture import DiscoverRequest
engine.get_rule_discovery(llm_provider=my_llm)
result = await engine.discover_rules(DiscoverRequest(
    context="皇帝提高南方三省税收三倍",
    world_state={"国库": "空虚", "民怨": "高"},
))
# result.committed, result.skipped_duplicates, result.candidates

# Pattern 7: Validate a rule (sync, no LLM)
from generic_causal_architecture import CandidateRule
validation = engine.validate_rule(CandidateRule(
    source="提高税收", target="民变",
    relation_type="causes", confidence=0.7,
))

# Pattern 8: Runtime feedback loop
from generic_causal_architecture import FeedbackRequest
result = engine.process_feedback(FeedbackRequest(
    rule_source="提高税收", rule_target="民变",
    rule_relation_type="causes",
    predicted_outcome="民变",
    actual_outcome="民众忍让",
    match=False,
))

# Pattern 9: REST API call
import httpx
resp = httpx.get("http://host:8080/api/chain/forward", params={"entity": "格物", "depth": 5})

# Pattern 10: Meta-pattern fallback reasoning
matches = engine.match_meta_patterns("天灾导致粮食减产，国库本就空虚", top_k=3)
for m in matches:
    print(f"  {m['pattern']['name']}: {m['pattern']['abstract_logic']} (score={m['match_score']})")

# Pattern 11: Conditional rule checking
from generic_causal_architecture import Relation
rule = Relation("A", "B", "causes", 0.8, conditions={"catalysts": ["x"], "inhibitors": ["y"]})
if rule.matches_conditions({"x": True, "z": True}):
    print("Rule fires!")
```
