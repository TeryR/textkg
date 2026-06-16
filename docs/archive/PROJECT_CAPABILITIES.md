# Causal Engine - 项目能力说明

> 本文档描述引擎**实际已实现**的功能，供 AI 助手设计应用层时参考。

## 安装

```bash
pip install causal-engine          # 核心引擎（零外部依赖，含 Game SDK）
pip install causal-engine[llm]     # + LLM 集成（OpenAI / Claude / Ollama）
pip install causal-engine[all]     # + 全部可选依赖
```

| 安装方式 | 包含内容 | 适用场景 |
|---------|---------|---------|
| `pip install causal-engine` | Game SDK + CausalEngine + MemoryStorage + LancetMethod + CausalGraph | 游戏开发、原型验证 |
| `pip install causal-engine[llm]` | 上述 + LLM Provider（OpenAI/Claude/Ollama） | 需要 AI 辅助推理 |
| `pip install causal-engine[all]` | 上述 + PostgreSQL + 向量搜索 + 全部依赖 | 生产环境 |

**当前版本**：v3.3.0 | **PyPI**：`https://pypi.org/project/causal-engine/`

## 一句话描述

这是一个**通用因果推断引擎**。它不绑定任何领域——核心只认识四种关系（causes/enables/prevents/correlates）和一套传递推理规则。任何文本数据只要能提取出实体和因果关系，引擎就能推理。

## 已有数据（PostgreSQL 规则库）

**重要**：PostgreSQL 里已经存有大量因果规则，可直接用于游戏：

| 数据 | 数量 | 说明 |
|------|------|------|
| 实体 | **18,000+** | 概念、事件、状态 |
| 因果关系 | **8,500+** | causes/enables/prevents/correlates |
| 来源 | 166 部古籍 | 已提取、已对齐、可直接用 |

**这些是通用因果规则库，可用于任何需要因果推理的场景：游戏、学术研究、政策分析、法律推断、历史预测等。**

来源虽然是古籍，但提取出来的是**通用因果规则**（如"暴政→民变"、"仁政→稳定"）。应用可以直接连接 PostgreSQL 使用这些规则，也可以导出为 Rule Pack JSON 离线使用。

**规则数量会影响性能吗？**

不会。核心方法（`check`、`decide`、`consequences`）都是局部操作，只处理"从起点可达的节点"，不遍历全图。18,000+ 实体完全没问题。

| 方法 | 复杂度 | 受总规则数影响？ |
|------|--------|-----------------|
| `check(source, target)` | O(1) | ❌ 不受影响 |
| `consequences(entity)` | O(可达节点) | ❌ 只受局部图密度影响 |
| `decide()` | O(可达节点) | ❌ 只处理相关规则 |
| `search(keyword)` | O(n) | ⚠️ 有 limit，实际 O(limit) |

真正影响性能的是单个节点的**出度**（一个实体直接导致多少其他实体）和遍历**深度**（默认 5 层）。

内存占用：18,000 实体 + 8,500 关系 ≈ 几十 MB，可忽略。

## 选型指引（你应该用哪种模式）

```
你的应用是什么类型？
│
├─ 游戏开发（最推荐）
│  → from causal_engine.game import CausalGame
│  → 25 个游戏友好方法，零内部知识要求
│  → 内置：决策后果、因果链追踪、深度推理、NPC 模拟
│  → 支持 MemoryStorage（无需数据库）或 PostgreSQL（全功能 + 已有规则）
│
├─ Python 项目（非游戏：CLI、Jupyter、后端服务）
│  → 直接 import CausalEngine，用 MemoryStorage
│  → 可用：注入规则、验证、反馈、元模式、搜索、因果链追踪
│  → 因果链追踪需先 load_rules("path/to/rules.json")
│
├─ 前端 / 其他语言 / 微服务
│  → 起 REST API server，HTTP 调用
│  → 需要 PostgreSQL
│  → 全部 18 个端点可用
│
└─ 生产环境 + 使用已有规则库
   → PostgreSQL + KG Reasoner + API + (可选)LLM
   → 18000+ 实体、8500+ 关系立即可用
   → 全部功能可用
```

**游戏开发者直接用 `CausalGame`**，不用学内部架构。其他场景用 `MemoryStorage` 就够了——注入规则、验证冲突、反馈调整、元模式推理、因果链追踪（需 load_rules），这些都不需要数据库。数据库只在需要"使用 PostgreSQL 已有历史数据"时才需要。

## 架构分层（已实现）

```
┌─────────────────────────────────────────┐
│          应用层（待设计）                 │  ← 你要做的应用
├─────────────────────────────────────────┤
│  Game SDK (CausalGame, 25个方法)        │  ← 游戏开发首选入口
│  REST API (query_api.py, 18个端点)     │  ← 前端/微服务入口
├─────────────────────────────────────────┤
│  领域适配器（HistoryAdapter 已实现）      │  ← 可插拔，换领域换适配器
│  LancetMethod (4层任务分解)              │  ← L1规则→L2统计→L3符号→L4大模型
│  IterativeWorkflow (自改进迭代)          │  ← 质量自动提升
├─────────────────────────────────────────┤
│  CausalEngine + KGReasoner              │  ← 通用核心，零领域依赖
│  + MultiAgentSimulator                  │
│  + CausalGraph (图分析)                  │  ← 路径查找、模式识别、子图
├─────────────────────────────────────────┤
│  LLM Provider (OpenAI/Claude/Ollama)    │  ← 统一 LLM 接口 + 成本追踪
├─────────────────────────────────────────┤
│  StorageInterface                       │  ← 抽象接口，可换实现
│  ├ MemoryStorage (纯内存，无需数据库)    │  ← 开发/测试/游戏用
│  ├ SQLiteStorage (SQLite 文件)          │  ← 小型应用，离线场景
│  └ PostgreSQLStorage (AGE图+pgvector)   │  ← 生产环境，KG推理
└─────────────────────────────────────────┘
```

## 核心能力（代码已实现）

### 能力 1：因果链条追踪

输入一个概念名，追踪它"导致了什么"或"被什么导致"，支持多步传递。

```
输入：entity_name="格物", direction="forward"
输出：
  格物 → 致知 (causes, conf=0.92)
  格物 → 致知 → 诚意 (causes→enables, conf=0.78)
  格物 → 致知 → 诚意 → 正心 (conf=0.65)
  ...
```

传递规则（硬编码在代码中）：
- `causes` → `causes`/`enables` 可传递
- `prevents` → 翻转因果方向
- `correlates` → 不传递
- 置信度衰减：`conf = ∏(每步conf) × 0.92^(步数-1)`，上限 0.95

### 能力 2：两个概念之间的因果路径

给定两个概念，找出所有因果路径连接它们。

```
输入：source="修身", target="治国"
输出：
  修身 → 齐家 → 治国 (2步, conf=0.71)
  修身 → 正心 → 诚意 → 齐家 → 治国 (4步, conf=0.48)
```

### 能力 3：发现隐含关系

通过传递性推理，发现数据库中没有但逻辑上成立的关系。

```
已有：A→B (causes), B→C (causes)
推出：A→C (causes, inferred)  ← 这个关系原先不在数据库里
```

支持批量发现并可持久化到数据库（标记 `is_inferred=true`）。

### 能力 4：知识搜索

两种搜索方式：
- **关键词搜索**：对 `knowledge` 表的 `name` 和 `content` 做 ILIKE 模糊匹配
- **语义搜索**：调用 SiliconFlow Embedding API 生成向量，用 pgvector 做余弦相似度搜索

每条知识包含：name、content、knowledge_type、confidence、sources（来源文献）、relations（关系列表）。

### 能力 5：实体检索与关系浏览

- 按名字搜索实体（`unified_entities` 表）
- 查看实体详情：别名、来源文献、前向关系、后向关系、关联知识
- 每个实体有 `canonical_name`、`traditions`、`sources` 等元数据

### 能力 6：多智能体模拟

5 个不同策略的智能体在知识图谱构成的"世界"中行动：

| 策略 | 行为 |
|------|------|
| analyst | 选择高置信度关系深入分析 |
| explorer | 探索低连接度实体 |
| skeptic | 质疑高置信度关系 |
| synthesizer | 跨文本/跨来源综合发现 |
| predictor | 基于因果链预测结果 |

模拟后输出：涌现模式（热点收敛、行为多样性、网络增长）、共识发现、整体置信度。

### 能力 7：事件级因果推断

对两个事件做 7 步因果检查：时序、必要性、充分性、直接性、混杂因素、证据强度、机制解释。返回是否构成因果关系 + 置信度 + 推理链 + 替代解释。

注意：这个功能基于 `events` 表和 `relations` 表，是事件粒度的。当前数据库主要是实体粒度的 KG 数据，所以应用层更多用的是能力 1-5。

### 能力 8：LLM 集成（可选）

支持 OpenAI / Claude / Ollama 三种 LLM Provider，用于：
- 知识提取（从文本中提取因果知识）
- 因果推断辅助

需要配置 API Key，不配也能用核心的 KG 推理功能。

### 能力 9：动作注入与后果预测（Action Injection）

这是**应用层接入引擎的主要接口**。注入一个动作（附带因果关系），引擎自动：
1. 在 KG 中创建不存在的实体
2. 持久化声明的关系到数据库
3. 更新内存图（无需全量重载）
4. 从每个目标实体向前追踪因果链
5. 返回直接效果 + 多步连锁后果预测

```
输入：
  action = Action(
      name="提高南方税收",
      relations=[
          ActionRelation(source="提高税收", target="民众不满", relation_type="causes", confidence=0.82),
          ActionRelation(source="提高税收", target="国库充盈", relation_type="causes", confidence=0.90),
      ]
  )

输出：
  immediate_effects: [民众不满, 国库充盈]
  downstream_effects:
    民众不满 → 民变 (causes, conf=0.68)
    民众不满 → 谋士劝谏 (enables, conf=0.55)
    国库充盈 → 军力增强 (enables, conf=0.72)
  chains_found: 5
```

**关键特性**：
- 实体不存在时自动创建（标记为 `action_entity`）
- 关系已存在时不重复写入
- 内存图增量更新，不需要重新 load_graph()
- 支持 causes / enables / prevents / correlates 四种关系

### 能力 10：规则发现与反馈（Rule Discovery）

引擎可以在运行时发现新的因果规则，并根据反馈调整置信度。

**发现流程**：
```
应用层提供情境 + 世界状态
    → 引擎调 LLM 生成候选规则
    → 自动去重 + 冲突检测
    → 分级入库（A/B/C）
    → 返回发现结果
```

**反馈流程**：
```
引擎预测: 提高税收 → 民变
游戏实际: 提高税收 → 民众忍让（没民变）
    → 应用层调 process_feedback(match=False)
    → 引擎降低该规则置信度
    → 建议触发 discover_rules 补充缺失规则
```

**规则分级**：

| 级别 | 来源 | 最低置信度 | 说明 |
|------|------|-----------|------|
| A | 文献提取 / 高置信发现 | 0.8 | 高可信 |
| B | LLM 发现 / 设计师审核 | 0.5 | 待验证 |
| C | 低置信 / 有冲突 | 0.3 | 参考用 |

### 统一协议层（Protocol）

所有应用层与引擎之间的数据交互，统一使用 `protocol.py` 中的标准模型：

| 模型 | 用途 |
|------|------|
| `Relation` | 一条因果边（source, target, relation_type, confidence, **conditions**） |
| `ActionRequest` | 动作注入请求 |
| `Chain` / `ChainLink` | 因果链和链中单步 |
| `ActionResult` | 动作注入结果 |
| `CandidateRule` | 候选规则（含催化剂、抑制剂） |
| `ValidationResult` | 规则验证结果（去重、冲突检测） |
| `DiscoverRequest` / `DiscoverResult` | 规则发现请求/结果 |
| `FeedbackRequest` | 运行时反馈 |
| `RelationType` | 关系类型枚举（causes/enables/prevents/correlates） |
| `RuleLevel` | 规则等级枚举（A/B/C） |

**关键约束**：
- `relation_type` 只接受四种值，传入其他值直接报 ValueError
- `confidence` 范围 0.0-1.0，超出报错
- 所有模型都有 `to_dict()` 方法，可直接 JSON 序列化
- `Relation.conditions` 支持催化剂/抑制剂条件过滤

### 能力 11：元模式推理（Meta-Pattern Fallback）

当事件级规则匹配不到时，引擎可回退到抽象元模式提供推理指导。

**内置 8 个种子模式**：

| 模式名称 | 抽象逻辑 | 通用性 |
|----------|---------|--------|
| 资源耗尽崩溃 | 过度消耗 → 枯竭 → 崩溃 | high |
| 压迫反抗循环 | 压迫 → 不满 → 反抗 → 更替 | high |
| 过度扩张反噬 | 扩张 → 分散 → 衰退 | high |
| 制度僵化锁定 | 固化 → 创新受阻 → 淘汰 | high |
| 外部冲击催化 | 外部冲击 + 内部隐患 → 崩溃 | high |
| 技术扩散竞赛 | 创新 → 模仿 → 优势消失 | medium |
| 信任崩塌连锁 | 信任危机 → 合作瓦解 → 连锁崩溃 | high |
| 补偿适得其反 | 短期补偿 → 掩盖根因 → 恶化 | medium |

**匹配方式**：
1. **关键词匹配**（快速，无需 LLM）：`engine.match_meta_patterns(context)`
2. **语义匹配**（准确，需 LLM）：`await engine.match_meta_patterns_semantic(context)`

**支持自定义模式**：`engine.add_meta_pattern(MetaPattern(...))`

### 能力 12：条件规则（Conditional Rules）

规则可以有条件——只有在特定世界状态下才生效。

**条件结构**：
```python
conditions = {
    "catalysts": ["战争状态"],    # 至少一个存在才生效
    "inhibitors": ["和平条约"],   # 任一存在就不生效
}
```

**检查方式**：应用层提供当前世界状态，引擎判断规则是否适用。
```python
rule.matches_conditions({"战争状态": True})  # True
rule.matches_conditions({"和平条约": True})  # False
```

### 能力 13：Game SDK（CausalGame — 游戏开发者入口）

**`from causal_engine.game import CausalGame`** — 游戏开发首选入口。25 个方法，零内部架构知识。

**核心方法**：
- `decide(actor, action, effects)` — 玩家/NPC 做决策，引擎预测连锁后果
- `check(source, target)` — 查询关系（返回 `strength` 而非 `confidence`）
- `consequences(entity)` — 追踪"导致了什么"
- `save()` / `CausalGame.load()` — 游戏存档/读档

**场景化命名**（不用学术术语）：

| 场景 | 字段名 | 含义 |
|------|--------|------|
| 规则查询 (`check`) | `strength` | 规则有多牢靠 |
| 链式预测 (`consequences`, `trace`) | `likelihood` | 后果有多可能 |
| 深度推理 (`is_cause`, `why`) | `certainty` | 引擎有多确定 |

**数据类**：
- `DecisionResult` — decide() 的返回值（actor, action, immediate, chains, entities_affected）
- `RelationInfo` — check() 的返回值（source, target, type, strength, found）
- `PatternMatch` — match_pattern() 的返回值（name, description, score, advice）

所有数据类都有 `to_dict()` 方法用于 JSON 序列化。

**无需数据库**：`CausalGame("data/rules.json")` 即可启动，规则从 JSON 加载。

### 能力 14：LANCET 7维深度推理

对"**A 是否真的导致 B**"做全面检查，不是简单的数据库查找，而是 7 个维度的深度分析：

| 维度 | 检查什么 |
|------|---------|
| temporal（时序） | A 是否在 B 之前发生？ |
| necessity（必要性） | 没有 A，B 会不会发生？ |
| sufficiency（充分性） | 有了 A，B 是否必然发生？ |
| directness（直接性） | A 是直接导致 B 还是通过中间变量？ |
| confounding（混杂） | 是否有第三方因素同时影响 A 和 B？ |
| evidence_strength（证据） | 支持这个因果的证据有多强？ |
| mechanism（机制） | A 导致 B 的具体机制是什么？ |

**Game SDK 入口**：
```python
result = game.is_cause("high taxes", "rebellion")
# result["is_cause"] → True/False
# result["certainty"] → 0.88
# result["checks"] → 7个维度的详细检查结果
# result["reasoning"] → 推理链
# result["alternatives"] → 替代解释

narrative = game.why("tyranny", "rebellion")["narrative"]
# "Tyranny leads to rebellion: sustained oppression -> uprising (certainty: 88%)"

certainty = game.certainty_of("trade", "prosperity")  # → 0.75 (float)
```

### 能力 15：因果网络图与隐含关系发现

**构建完整因果网络**：
```python
graph = game.network()  # 全图
graph = game.network(["tyranny", "rebellion", "trade"])  # 按实体过滤
# {"tyranny": [{"target": "rebellion", "type": "causes", "strength": 0.9}], ...}
```

**发现隐含关系**（通过传递性推理）：
```python
hidden = game.discover_hidden(min_strength=0.6, max_depth=3)
# 发现 A→B→C 中隐含的 A→C
# 返回: source, target, relation_type, likelihood, chain_length, evidence_chain
```

**底层 CausalGraph 模块**（独立使用）：
- `find_causal_chains(source, target)` — 两事件间所有路径
- `find_common_causes(e1, e2)` — 共同祖先
- `identify_causal_patterns(event)` — 识别因果模式（直接、链式、共同原因、混杂、中介）
- `extract_subgraph(events)` — 提取子图

### 能力 16：LLM Provider 统一接口

统一封装 OpenAI / Claude / Ollama（本地免费），支持 5 种创建方式和成本追踪。

```python
from generic_causal_architecture.llm import create_llm_provider

# 云端
llm = create_llm_provider({"provider": "openai", "api_key": "sk-...", "model": "gpt-4"})

# 本地（免费，离线）
llm = create_llm_provider({"provider": "local", "model": "qwen2.5:7b"})

# 混合（云端优先，失败自动降级到本地）
llm = create_llm_provider({
    "provider": "hybrid",
    "primary": {"provider": "openai", "api_key": "sk-...", "model": "gpt-4"},
    "fallback": {"provider": "local", "model": "qwen2.5:7b"},
})

# 调用
response = await llm.chat([{"role": "user", "content": "..."}])  # → str
usage = llm.get_usage()  # → {"total_tokens": ..., "cost_usd": ..., "avg_latency_sec": ...}
```

### 能力 17：LancetMethod 4层任务分解

将复杂任务自动路由到成本最低的解决方案：

```
L1 (规则引擎)   → 正则、关键词、时序检查     ($0, <1ms)
L2 (统计计算)   → 相似度、共现分析           ($0, <10ms)
L3 (符号推理)   → 逻辑推理、因果链           ($0, <100ms)
L4 (大模型)     → GPT-4 / Claude / 本地模型  ($0.01-0.10, 1-3s)
```

```python
from generic_causal_architecture import LancetMethod

lancet = LancetMethod(config)
lancet.set_llm_client(llm)
subtasks = lancet.decompose_task({"type": "causal_inference", "description": "..."})
for subtask in subtasks:
    result = lancet.execute_subtask(subtask)
```

配合 `IterativeWorkflow` 可自动迭代优化质量：
```python
from generic_causal_architecture import IterativeWorkflow
workflow = IterativeWorkflow(engine, lancet)
results = workflow.run_multi_iteration(data, max_iterations=5, quality_threshold=0.8)
```

### 无数据库运行（MemoryStorage）

引擎支持纯内存运行，**不需要 PostgreSQL**。所有核心功能（inject_action、validate_rule、feedback、meta-patterns）均可在 MemoryStorage 上运行。

```python
# 方式 1：直接用引擎
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.storage import MemoryStorage

storage = MemoryStorage()
storage.initialize()
engine = CausalEngine(storage)
# 完整功能可用，零数据库依赖

# 方式 2：用 Game SDK（推荐游戏开发）
from causal_engine.game import CausalGame
game = CausalGame("data/rules.json")  # 从 JSON 加载规则
result = game.decide("player", "raise taxes", [
    ("high taxes", "anger", "causes", 0.8),
])
game.save("saves/slot1.json")  # 存档
```

**Rule Pack JSON 格式**（游戏存档/规则导入导出）：
```json
{
    "version": "1.0",
    "rules": [
        {"source": "high taxes", "target": "rebellion", "relation_type": "causes", "confidence": 0.85}
    ]
}
```

**端到端演示**：`python scripts/demo_e2e.py`（9步完整流程，无需任何外部依赖）

## 数据库结构（实际存在的表）

| 表 | 用途 | 数据量级 |
|----|------|---------|
| `knowledge` | 从文献提取的原始知识条目 | ~6000+ |
| `relations` | 知识条目之间的关系 | ~数千 |
| `events` | 事件（事件级因果推断用） | 较少 |
| `unified_entities` | 实体对齐后的统一实体 | ~18000 |
| `entity_relations` | 实体间因果关系 | ~8500 |
| AGE 图 `causal_graph` | Apache AGE 图数据库 | 同上 |

`entity_relations` 中的关系类型：`causes`、`enables`、`correlates`、`prevents`

## 可用的 API 端点（query_api.py）

所有端点已实现，无占位符。

| 端点 | 功能 |
|------|------|
| `GET /api/search?q=keyword` | 关键词搜索 |
| `GET /api/semantic_search?q=text` | 语义搜索（需配置 embedding） |
| `GET /api/knowledge/{id}` | 知识条目详情 |
| `GET /api/causal_chain/{id}` | 知识条目的因果网络 |
| `GET /api/random_chain` | 随机一条因果链 |
| `GET /api/entity/search?q=name` | 实体搜索 |
| `GET /api/chain/forward?entity=name` | 前向因果链 |
| `GET /api/chain/backward?entity=name` | 后向因果链 |
| `GET /api/chain/between?source=A&target=B` | 两概念间因果路径 |
| `GET /api/discover?min_confidence=0.5` | 发现隐含关系 |
| `GET /api/entity/{id}` | 实体详情+关系 |
| `GET /api/stats` | 系统统计 |
| `GET /api/simulate?steps=8` | 多智能体模拟 |
| `POST /api/action/inject` | **注入动作 + 预测后果**（应用层核心接口） |
| `POST /api/rules/discover` | **发现新因果规则**（需 LLM） |
| `POST /api/rules/validate` | **验证候选规则**（去重 + 冲突检测） |
| `POST /api/rules/feedback` | **运行时反馈**（预测对不对） |
| `POST /api/rules/adjust_confidence` | **调整规则置信度** |

## 可用的 Python API

```python
# 初始化（生产环境 - PostgreSQL）
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.storage.postgresql_storage import PostgreSQLStorage

storage = PostgreSQLStorage("postgresql://user:pass@host:5432/dbname")
storage.initialize()
engine = CausalEngine(storage)
# KG reasoner 自动加载（PostgreSQLStorage 时）

# 初始化（开发/测试 - 无需数据库）
from generic_causal_architecture.storage import MemoryStorage
storage = MemoryStorage()
storage.initialize()
engine = CausalEngine(storage)
# 所有功能可用：inject_action, validate_rule, feedback, meta-patterns

# 因果链追踪
chains = engine.trace_chain("仁政", direction="forward", max_depth=4)

# 两概念间路径
chains = engine.find_chain_between("修身", "治国", max_depth=6)

# 发现隐含关系
new_rels = engine.discover_relations(min_confidence=0.6, max_length=3)
result = engine.persist_discoveries(min_confidence=0.6, max_length=3)

# 动作注入与后果预测（应用层核心接口）
from generic_causal_architecture import Action, ActionRelation
action = Action(
    name="提高南方税收",
    relations=[
        ActionRelation(source="提高税收", target="民众不满", relation_type="causes", confidence=0.82),
        ActionRelation(source="提高税收", target="国库充盈", relation_type="causes", confidence=0.90),
    ]
)
result = engine.inject_action(action, trace_depth=4)
# result.immediate_effects → 直接效果
# result.downstream_effects → 连锁后果
# result.consequence_chains → 完整因果链（Python 对象）
# result.to_dict()["chains"] → 完整因果链（JSON 序列化）
# result.relations_added → 写入了几条新关系

# 规则发现（需要 LLM provider）
from generic_causal_architecture import DiscoverRequest, FeedbackRequest
from generic_causal_architecture.llm import create_llm_provider

llm = create_llm_provider({"provider": "openai", "api_key": "sk-...", "model": "gpt-4"})
engine.get_rule_discovery(llm_provider=llm)

result = await engine.discover_rules(DiscoverRequest(
    context="皇帝提高南方三省税收三倍，民众怨声载道",
    world_state={"国库": "空虚", "民怨": "高"},
    max_candidates=5,
))
# result.committed → 入库了几条
# result.skipped_duplicates → 重复了几条
# result.conflicts_found → 冲突了几条
# result.candidates → 所有候选规则

# 验证单条规则（不需要 LLM）
from generic_causal_architecture import CandidateRule
rule = CandidateRule(source="提高税收", target="民变", relation_type="causes", confidence=0.7)
validation = engine.validate_rule(rule)
# validation.is_valid → 是否有效
# validation.is_duplicate → 是否重复
# validation.conflicts → 冲突列表
# validation.recommended_level → 建议等级

# 运行时反馈
feedback = FeedbackRequest(
    rule_source="提高税收", rule_target="民变", rule_relation_type="causes",
    predicted_outcome="民变", actual_outcome="民众忍让", match=False,
)
result = engine.process_feedback(feedback)
# 预测不匹配 → 自动降低置信度 + 建议触发发现

# 事件级因果推断
has_causal = engine.infer_causality(event_a, event_b)
confidence = engine.get_causal_confidence(event_a, event_b)
explanation = engine.explain_causality(event_a, event_b)

# 直接用 KG Reasoner
from generic_causal_architecture.core.kg_reasoner import KnowledgeGraphReasoner
reasoner = KnowledgeGraphReasoner(storage)
reasoner.load_graph()
chains = reasoner.trace_forward("格物")
chains = reasoner.trace_backward("格物")
chains = reasoner.trace_between("格物", "治国")
inferred = reasoner.discover_transitive(min_confidence=0.5)
reasoner.persist_discoveries()

# 多智能体模拟
from generic_causal_architecture.simulation.multi_agent_simulator import MultiAgentSimulator
sim = MultiAgentSimulator(storage, num_agents=5)
sim.build_world_from_kg()
sim.create_agents()
result = sim.simulate_sync(steps=8)
# result.emergence_patterns, result.consensus_findings, result.confidence

# 历史领域适配器（可选）
from generic_causal_architecture.adapters.history_adapter import HistoryAdapter
adapter = HistoryAdapter()
events = adapter.parse_historical_text("文本内容")
entities = adapter.extract_historical_entities("文本内容")

# LLM 调用（可选，需 API Key）
from generic_causal_architecture.llm import create_llm_provider
llm = create_llm_provider({"provider": "openai", "api_key": "sk-...", "model": "gpt-4"})
response = await llm.chat([{"role": "user", "content": "..."}])

# 元模式推理（事件规则匹配不到时的 fallback）
matches = engine.match_meta_patterns("国库空虚，民众反抗", top_k=3)
for m in matches:
    print(f"{m['pattern']['name']}: {m['pattern']['abstract_logic']} (score={m['match_score']})")

# 添加自定义元模式
from generic_causal_architecture import MetaPattern
engine.add_meta_pattern(MetaPattern(
    name="技术颠覆",
    abstract_logic="新技术出现 → 旧技术淘汰 → 行业格局重塑",
    generality="high", confidence=0.80,
    keywords=["技术", "颠覆", "淘汰", "创新"],
))

# 条件规则
from generic_causal_architecture import Relation, Action, ActionRelation
rule = Relation("外敌入侵", "征兵动员", "causes", 0.85,
    conditions={"catalysts": ["战争状态"], "inhibitors": ["和平条约"]})
rule.matches_conditions({"战争状态": True})  # True
rule.matches_conditions({"和平条约": True})  # False

# ═══════════════════════════════════════
# Game SDK（游戏开发首选入口，pip install causal-engine）
# ═══════════════════════════════════════
from causal_engine.game import CausalGame
game = CausalGame("data/rules.json")  # 无需数据库

result = game.decide("player", "raise taxes", [
    ("high taxes", "public anger", "causes", 0.8),
])
# result.immediate → 直接效果
# result.chains → 连锁后果链
# result.entities_affected → 受影响实体

rel = game.check("tyranny", "rebellion")
# rel.strength → 0.9 (规则强度)

is_it = game.is_cause("high taxes", "rebellion")
# is_it["is_cause"] → True, is_it["certainty"] → 0.88
# is_it["checks"] → 7维检查 (时序/必要性/充分性/直接性/混杂/证据/机制)

explanation = game.why("tyranny", "rebellion")
# explanation["narrative"] → "Tyranny leads to rebellion: ..."

graph = game.network(["tyranny", "rebellion"])  # 因果网络图
hidden = game.discover_hidden(min_strength=0.6)  # 发现隐含关系
game.save("saves/slot1.json")  # 游戏存档
game2 = CausalGame.load("saves/slot1.json")  # 读档

# ═══════════════════════════════════════
# LancetMethod + IterativeWorkflow
# ═══════════════════════════════════════
from generic_causal_architecture import LancetMethod, IterativeWorkflow

lancet = LancetMethod(config)
lancet.set_llm_client(llm)
subtasks = lancet.decompose_task({"type": "causal_inference", "description": "..."})
for subtask in subtasks:
    result = lancet.execute_subtask(subtask)

workflow = IterativeWorkflow(engine, lancet)
results = workflow.run_multi_iteration(data, max_iterations=5, quality_threshold=0.8)

# ═══════════════════════════════════════
# CausalGraph（图分析）
# ═══════════════════════════════════════
from generic_causal_architecture.graph import CausalGraph
graph_mod = CausalGraph(storage)
graph_mod.initialize()
paths = graph_mod.find_causal_chains("e1", "e2", max_depth=5)
patterns = graph_mod.identify_causal_patterns("e1")
stats = graph_mod.get_graph_statistics()
```

## 不存在的功能（避免误用）

以下功能在文档中出现过但**代码未实现或不可用**：
- 没有 Redis 缓存（有 `cache` optional dependency 但未集成）
- 没有 Web 管理界面（`web_admin.py` 存在但未验证可用性）
- 没有 Prometheus/Grafana 监控
- 没有认证/鉴权（API 完全开放）
- 没有前端界面
- 没有数据导入的 Web 界面（只有命令行脚本）

## 适合设计的应用类型

基于以上能力，适合设计以下应用：

1. **游戏世界引擎**（⭐ 最推荐）：用 `CausalGame` SDK 构建 NPC AI、决策后果系统、因果链式事件
2. **因果探索工具**：输入概念，可视化因果链路
3. **知识问答**：基于因果图谱回答"为什么""导致什么"类问题
4. **因果验证器**：用 `is_cause()` 做 7 维深度推理验证因果假设
5. **跨文本发现**：展示不同来源文献中共同出现的因果模式
6. **模拟推演**：运行多智能体模拟，展示涌现现象
7. **历史分析**：基于 HistoryAdapter 做历史事件因果分析
8. **决策支持系统**：输入决策方案，引擎预测因果链后果
9. **规则引擎**：用 LancetMethod 4层分解 + IterativeWorkflow 自改进，构建专业领域因果规则
