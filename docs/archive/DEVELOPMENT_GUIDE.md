# 应用层开发指南

**最后更新**: 2026-04-03
**适用版本**: v3.0+

---

## 一、架构总览

```
┌─────────────────────────────────────────────────────┐
│                   应用层 (你构建)                     │
│   Web 前端 / CLI 工具 / API 服务 / 游戏模组          │
├─────────────────────────────────────────────────────┤
│              query_api.py (REST API, 13 个端点)       │
│              CausalEngine (Python API)                │
├──────────┬──────────┬──────────┬────────────────────┤
│ KG Reasoner │  Storage  │ LLM      │ MultiAgent        │
│ (链式推理)  │(PostgreSQL)│ (提取/嵌入) │ (多智能体模拟)    │
└──────────┴──────────┴──────────┴────────────────────┘
```

**核心原则**: 古籍、哲学、经济学、法律... 任何文本都是燃料。引擎本身是通用的。

---

## 二、快速开始

### 2.1 最小可用代码（3 行启动）

```python
from generic_causal_architecture import CausalEngine, PostgreSQLStorage

storage = PostgreSQLStorage("postgresql://postgres:password@localhost:5432/causal_db")
storage.initialize()
engine = CausalEngine(storage)
# engine.kg_reasoner 已自动加载（18573 节点，8522 边）
```

### 2.2 启动 REST API 服务

```bash
cd sources/generic-causal-architecture
python scripts/query_api.py
# 访问 http://localhost:8080/
```

### 2.3 运行多智能体模拟

```python
from generic_causal_architecture.simulation.multi_agent_simulator import MultiAgentSimulator

sim = MultiAgentSimulator(storage, num_agents=5)
sim.build_world_from_kg()     # 从知识图谱加载世界
sim.create_agents()           # 创建 5 个策略不同的智能体
result = sim.simulate_sync(steps=8)
print(result.summary())
```

---

## 三、REST API 完整参考

服务地址: `http://localhost:8080`

### 3.1 知识搜索

| 方法 | 路径 | 说明 | 关键参数 |
|------|------|------|----------|
| GET | `/api/search?q=&limit=20` | 关键词搜索 | `q`: 搜索词 |
| GET | `/api/semantic_search?q=&limit=20` | 语义搜索（向量） | `q`: 自然语言问题 |
| GET | `/api/knowledge/{id}` | 知识条目详情 | `id`: knowledge UUID |
| GET | `/api/causal_chain/{id}?depth=2` | 知识级因果网络 | `id`: knowledge UUID |

**关键词搜索示例**:
```
GET /api/search?q=火攻&limit=10
→ { results: [...], total: 23, mode: "keyword" }
```

**语义搜索示例**:
```
GET /api/semantic_search?q=如何用火攻打败敌人
→ { results: [...], mode: "semantic", 每条带 similarity }
```

### 3.2 实体与图谱

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/entity/search?q=&limit=10` | 搜索实体 |
| GET | `/api/entity/{entity_id}` | 实体详情（含关系） |
| GET | `/api/stats` | 全局统计（含 KG 层） |

**实体详情返回结构**:
```json
{
  "id": "uuid",
  "canonical_name": "火攻",
  "aliases": "...",
  "traditions": ["兵家", "法家"],
  "sources": ["孙子兵法", "三国演义"],
  "forward_relations": [          // 该实体 → 其他实体
    {"target_name": "胜利", "relation_type": "enables", "confidence": 0.82}
  ],
  "backward_relations": [         // 其他实体 → 该实体
    {"source_name": "东风", "relation_type": "causes", "confidence": 0.75}
  ],
  "related_knowledge": [...]      // 关联的知识条目
}
```

**统计接口返回结构**:
```json
{
  "knowledge_count": 19908,
  "relation_count": 8577,
  "knowledge_graph": {
    "entity_count": 18573,
    "entity_relation_count": 8522,
    "inferred_relation_count": 0,
    "entity_relation_types": [...]
  },
  "engine": {
    "kg_reasoner_loaded": true,
    "kg_nodes": 18573,
    "kg_edges": 8522
  }
}
```

### 3.3 链式推理（核心能力）

| 方法 | 路径 | 说明 | 参数 |
|------|------|------|------|
| GET | `/api/chain/forward?entity=&max_depth=4` | 前向追踪（后果链） | entity: 实体名 |
| GET | `/api/chain/backward?entity=&max_depth=4` | 后向追踪（原因链） | entity: 实体名 |
| GET | `/api/chain/between?source=&target=` | 两实体间路径 | source, target: 实体名 |
| GET | `/api/discover?min_conf=0.5&persist=false` | 发现隐含关系 | persist=true 写入数据库 |

**前向追踪示例** — "火攻"会导致什么？
```
GET /api/chain/forward?entity=火攻&max_depth=4
→ {
    chains_found: 12,
    chains: [
      {
        start: "火攻", end: "城池陷落",
        confidence: 0.68, length: 3, cross_text: true,
        chain: [
          {from: "火攻", to: "粮草焚毁", type: "causes", conf: 0.85},
          {from: "粮草焚毁", to: "士气低落", type: "causes", conf: 0.78},
          {from: "士气低落", to: "城池陷落", type: "enables", conf: 0.92}
        ]
      },
      ...
    ]
  }
```

**发现隐含关系示例**:
```
GET /api/discover?min_confidence=0.5&persist=true
→ { mode: "persisted", discovered: 187, inserted: 187, skipped: 0 }
// 发现 A→B 和 B→C 但没有 A→C 的传递性关系，自动补全
```

### 3.4 探索与模拟

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/random_chain?depth=2` | 随机探索一个因果网络 |
| GET | `/api/simulate?steps=8` | 运行多智能体模拟 |

**模拟结果示例**:
```json
{
  "simulation_id": "sim_a1b2c3d4",
  "num_agents": 5,
  "total_steps": 8,
  "confidence": 0.72,
  "emergence_patterns": [
    {"type": "hotspot_convergence", "description": "热点收敛: 战争 被激活 7 次"}
  ],
  "consensus_findings": [
    {"type": "entity_consensus", "entity": "谋略", "agreeing_agents": ["agent_0", "agent_2"]}
  ]
}
```

---

## 四、Python API 参考

### 4.1 CausalEngine — 主入口

```python
engine = CausalEngine(storage)
# PostgreSQLStorage 下自动加载 KG Reasoner
```

#### 因果推断（事件级）

| 方法 | 说明 | 返回 |
|------|------|------|
| `engine.infer_causality(a, b)` | 判断 a 是否导致 b | bool |
| `engine.get_causal_confidence(a, b)` | 置信度 | float (0~1) |
| `engine.explain_causality(a, b)` | 详细解释 | Dict（各检查项+理由链） |
| `engine.get_causal_network(events)` | 事件间因果网络图 | Dict[event_id → List[event_id]] |

#### 知识图谱推理（实体级）

| 方法 | 说明 | 返回 |
|------|------|------|
| `engine.trace_chain("火攻", "forward")` | 前向因果链 | List[Dict] |
| `engine.trace_chain("火攻", "backward")` | 后向因果链 | List[Dict] |
| `engine.find_chain_between("A", "B")` | A 到 B 的路径 | List[Dict] |
| `engine.discover_relations(conf=0.5)` | 发现隐含关系 | List[Dict] |
| `engine.persist_discoveries(conf=0.5)` | 持久化到数据库 | Dict{discovered, inserted} |

#### 系统方法

| 方法 | 说明 |
|------|------|
| `engine.get_stats()` | 引擎统计（缓存命中率、KG 规模） |
| `engine.enable_kg_reasoner()` | 手动重载 KG（数据更新后调用） |
| `engine.clear_cache()` | 清除因果推断缓存 |

### 4.2 KnowledgeGraphReasoner — 底层推理器

通常不需要直接使用，CausalEngine 会代理。高级场景可直接调用：

```python
reasoner = engine.kg_reasoner

# 加载/重载
nodes, edges = reasoner.load_graph()

# 链式追踪（返回结构化对象）
chains = reasoner.trace_forward("火攻", max_depth=4)
for chain in chains:
    print(f"{' → '.join(l.source_name for l in chain.links)} → {chain.end_name}")
    print(f"  置信度: {chain.total_confidence:.3f}, 跨文本: {chain.cross_text}")

# 传递性发现
inferred = reasoner.discover_transitive(min_confidence=0.50, max_length=3)
for rel in inferred:
    print(f"{rel.source_name} --[{rel.relation_type}]--> {rel.target_name} ({rel.confidence:.3f})")

# 持久化
stats = reasoner.persist_discoveries()
print(f"插入 {stats['inserted']} 条推断关系")
```

### 4.3 PostgreSQLStorage — 存储层

```python
storage = PostgreSQLStorage(database_url="...")
storage.initialize()

# 知识操作
storage.add_knowledge(knowledge_dict)
k = storage.get_knowledge(knowledge_id)
results = storage.search_knowledge("关键词")
results = storage.query_knowledge_by_type("strategy")

# 图谱操作
stats = storage.get_graph_stats()
neighbors = storage.query_neighbors_via_graph(entity_id, direction="forward")
chain = storage.query_causal_chain_via_graph(src_id, tgt_id)

# 直接 SQL（灵活查询）
rows = storage._execute_sql(
    "SELECT * FROM public.unified_entities WHERE canonical_name ILIKE :name",
    {"name": "%火攻%"}
)
```

### 4.4 MultiAgentSimulator — 多智能体模拟

```python
from generic_causal_architecture.simulation.multi_agent_simulator import MultiAgentSimulator

# 创建和初始化
sim = MultiAgentSimulator(storage, num_agents=5)
n_ent, n_rel = sim.build_world_from_kg()   # 加载世界
sim.create_agents()                          # 默认 5 种策略

# 自定义智能体配置
sim.create_agents([
    {"agent_id": "analyst_1", "strategy": "analyst", "goals": ["找出关键节点"]},
    {"agent_id": "skeptic_1", "strategy": "skeptic"},
])

# 运行模拟
import asyncio
result = asyncio.run(sim.run_simulation(steps=10))
# 或同步版：
result = sim.simulate_sync(steps=10)

# 分析结果
print(result.summary())
for p in result.emergence_patterns:
    print(f"  [{p['type']}] {p['description']}")
for c in result.consensus_findings:
    print(f"  共识: {c['description']}")

# 查看时间线
for step in result.timeline[:3]:
    for d in step.agent_decisions:
        print(f"  Step {step.step} | {d['agent_id']} ({d['strategy']}): "
              f"{d.get('decision', {}).get('reason', '?')}")
```

**5 种智能体策略**:

| 策略 | 行为模式 | 适用场景 |
|------|----------|----------|
| `analyst` | 深入分析单点的前向因果链 | 找关键驱动因素 |
| `explorer` | 双向探索周围空间 | 发现未知连接 |
| `skeptic` | 质疑高置信度关系 | 质量审计 |
| `synthesizer` | 寻找跨文本/跨来源连接 | 知识融合 |
| `predictor` | 预测远期传导后果 | 趋势预测 |

---

## 五、典型集成模式

### 模式 1: Web 搜索 + 因果可视化

```python
# 后端
@app.get("/api/explore/{keyword}")
async def explore(keyword: str):
    engine = get_engine()

    # 1. 语义搜索相关知识
    knowledge = semantic_search(keyword)

    # 2. 对每个核心概念做前向追踪
    concepts = extract_concepts(knowledge)
    chain_results = {}
    for c in concepts[:5]:
        chains = engine.trace_chain(c, "forward", max_depth=3)
        chain_results[c] = chains[:10]

    # 3. 发现隐含关系
    discovered = engine.discover_relations(min_confidence=0.45)

    return {"knowledge": knowledge, "chains": chain_results, "discovered": discovered}

# 前端用 D3.js / ECharts 渲染因果网络图
```

### 模式 2: 定期批量发现 + 持久化

```python
# scripts/batch_discover.py — 可加入 cron 定时任务
from generic_causal_architecture import CausalEngine, PostgreSQLStorage

storage = PostgreSQLStorage(DB_URL)
storage.initialize()
engine = CausalEngine(storage)

# 每次运行发现新的传递性关系并写入 DB
result = engine.persist_discoveries(min_confidence=0.50, max_length=3)
print(f"新发现: {result['inserted']} 条关系已持久化")

# 下次加载时这些 is_inferred=True 的关系会参与推理
engine.enable_kg_reasoner()  # 重载以包含新关系
```

### 模式 3: 游戏中的因果决策引擎

```python
class GameDecisionEngine:
    def __init__(self):
        self.engine = CausalEngine(PostgreSQLStorage(DB_URL))

    def player_action(self, action: str) -> Dict:
        """玩家执行一个行动，返回可能的后果链."""
        chains = self.engine.trace_chain(action, "forward", max_depth=3)

        consequences = []
        for chain in chains:
            if chain.total_confidence > 0.5:
                consequences.append({
                    "outcome": chain.end_name,
                    "probability": chain.total_confidence,
                    "path": " → ".join(l.target_name for l in chain.links),
                    "cross_domain": chain.cross_text,  # 是否跨领域验证
                })

        return {
            "action": action,
            "possible_outcomes": sorted(consequences,
                                         key=lambda x: -x["probability"]),
        }

# 使用
engine = GameDecisionEngine()
result = engine.player_action("断敌粮道")
# → 可能导致: 敌军投降(0.72), 城池陷落(0.68), ...
```

### 模式 4: 学术研究辅助工具

```python
def research_query(topic: str):
    """输入研究主题，返回因果分析报告."""

    # 1. 搜索相关实体
    entities = search_entities(topic)

    report = {"topic": topic, "entities": [], "findings": []}

    for ent in entities[:8]:
        name = ent["canonical_name"]

        # 2. 双向因果链
        causes = engine.trace_chain(name, "backward", max_depth=3)
        effects = engine.trace_chain(name, "forward", max_depth=3)

        # 3. 跨文本验证（多来源交叉印证）
        cross_validated = [c for c in causes + effects if c.cross_text]

        report["entities"].append({
            "name": name,
            "cause_chains": len(causes),
            "effect_chains": len(effects),
            "cross_validated": len(cross_validated),
            "top_causes": [c.to_dict() for c in causes[:3]],
            "top_effects": [e.to_dict() for e in effects[:3]],
        })

    # 4. 发现该主题下隐含的因果关系
    discovered = engine.discover_relations(min_confidence=0.40)
    topic_related = [d for d in discovered
                     if any(e in d["source"] or e in d["target"]
                            for e in [e["name"] for e in entities])]
    report["findings"] = topic_related[:15]

    return report
```

---

## 六、数据模型速查

### 核心表

| 表名 | 记录数 | 说明 |
|------|--------|------|
| `knowledge` | 19,908 | 知识条目（LLM 提取的原始三元组） |
| `relations` | 8,577 | 知识级关系（knowledge.id → knowledge.id） |
| `unified_entities` | 18,573 | 统一实体（消歧后的概念） |
| `entity_relations` | 8,522+ | 实体级关系（entity → entity），含 `is_inferred` |

### 关系类型

| 类型 | 数量 | 含义 | 传递性 |
|------|------|------|--------|
| `causes` | 2,126 | 导致 | ✅ causes/enables |
| `enables` | 3,782 | 促进/使能 | ✅ causes/enables |
| `correlates` | 2,491 | 相关 | ❌ 不传递 |
| `prevents` | 178 | 阻止 | ✅ prevents（奇数次反转） |

### 置信度衰减公式

```
chain_confidence = (∏ link.confidence) × 0.92^(depth-1)
上限: 0.95
最小链置信: 0.40（低于此不返回）
```

---

## 七、开发注意事项

### 7.1 性能建议

| 场景 | 建议 |
|------|------|
| 首次请求 | KG Reasoner 需要 ~2s 加载 18573 节点到内存，之后所有链式推理 < 100ms |
| 深度追踪 | `max_depth=6` 可能产生大量链，建议前端默认 3-4 |
| discover | 全量发现需遍历所有实体，建议 `min_confidence >= 0.50` |
| simulate | 5 agent × 8 steps ≈ 3-5s，可异步执行 |
| 语义搜索 | 每次 API 调用 SiliconFlow 嵌入接口，约 200ms |

### 7.2 数据写入规范

- **知识提取**: 通过 `scripts/extract_knowledge.py`（LLM 提取）
- **实体对齐**: 通过 `scripts/_entity_alignment.py`（消歧合并）
- **关系增强**: 通过 `scripts/_relation_enhancement.py`（聚合到 entity_relations）
- **推断关系**: 通过 `engine.persist_discoveries()` 或 `GET /api/discover?persist=true`
- **不要直接写** `entity_relations` 的 `is_inferred=False` 行，那是原始数据

### 7.3 错误处理

```python
# KG Reasoner 未加载时
if not engine.kg_reasoner:
    return {"error": "KG reasoner requires PostgreSQLStorage"}

# 实体不存在时（trace 返回空列表）
chains = engine.trace_forward("不存在的实体")
# → [] （空列表，不是报错）

# 存储不可用时
try:
    storage._execute_sql(...)
except Exception as e:
    logger.error(f"DB error: {e}")
```

---

## 八、扩展方向

| 方向 | 当前状态 | 下一步 |
|------|----------|--------|
| 新文本导入 | 支持 JSON 格式 | 支持纯文本/PDF 自动提取 |
| 关系类型扩展 | 4 种 | 增加 implies, requires, contradicts 等 |
| 嵌入升级 | BGE-large-zh-v1.5 (1024d) | 可切换其他模型 |
| 时序推理 | 无 | 加入时间维度推理 |
| API 认证 | 无 | JWT / API Key |
| WebSocket | 无 | 实时推送模拟过程 |
| UI | 内嵌 HTML | 独立前端项目 |
