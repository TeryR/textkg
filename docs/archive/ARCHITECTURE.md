# Generic Causal Architecture - 架构文档

**最后更新**: 2026-04-02
**版本**: 3.0.0

---

## 系统概述

通用因果推断引擎 — 从任意文本中提取因果知识，构建因果图谱，进行链式推理和隐含关系发现。

> 古籍、哲学、经济学、法律文书... 任何文本都是燃料。引擎本身是通用的。

当前数据规模（以 166 部古籍为验证数据源）：
- 19,908 条知识条目（1024 维嵌入）
- 18,573 个统一实体
- 8,522 条实体关系
- 1,872 条传递性推理发现

---

## 整体架构

```
┌───────────────────────────────────────────────────────────────┐
│                        应用层                                  │
│  Web API (FastAPI)  │  CLI  │  查询脚本  │  分析平台           │
└───────────────────────────────────────────────────────────────┘
                               │
┌───────────────────────────────────────────────────────────────┐
│                      编排层                                    │
│  LLMOrchestrator  │  DomainAdapter  │  LLMProvider            │
│  (意图→数据→推断→解释)                                           │
└───────────────────────────────────────────────────────────────┘
                               │
┌───────────────────────────────────────────────────────────────┐
│                    CausalEngine 核心层                         │
│                                                               │
│  ┌──────────────────┐  ┌─────────────────────────────────┐   │
│  │  七步因果检验      │  │  KnowledgeGraphReasoner         │   │
│  │  (两事件推断)      │  │  · DFS 链式推理                 │   │
│  │                   │  │  · 传递性关系发现                │   │
│  │                   │  │  · 跨典籍检测                    │   │
│  └──────────────────┘  └─────────────────────────────────┘   │
│                                                               │
│  LancetMethod  │  IterativeWorkflow                           │
└───────────────────────────────────────────────────────────────┘
                               │
┌───────────────────────────────────────────────────────────────┐
│                    数据处理层                                   │
│  知识提取  →  实体对齐  →  关系增强  →  语义去重               │
└───────────────────────────────────────────────────────────────┘
                               │
┌───────────────────────────────────────────────────────────────┐
│                PostgreSQL 存储层                               │
│                                                               │
│  ┌──────────┐  ┌────────────────┐  ┌─────────────────────┐   │
│  │ knowledge│  │ unified_       │  │ entity_relations    │   │
│  │ 19,908条 │  │ entities       │  │ 8,522条             │   │
│  │ +1024d   │  │ 18,573个       │  │ 4种关系类型          │   │
│  │ 嵌入     │  │ +元数据         │  │ +置信度             │   │
│  └──────────┘  └────────────────┘  └─────────────────────┘   │
│                                                               │
│  扩展: Apache AGE (图) │ pgvector (向量) │ FTS (全文)         │
└───────────────────────────────────────────────────────────────┘
```

---

## 核心模块详解

### 1. CausalEngine（core/causal_engine.py）

因果推断引擎，集成两个推理子系统：

#### 七步因果检验

对两个事件进行严格的因果推断：

```
步骤1: 时序检查    → 原因是否在结果之前
步骤2: 必要性检查  → 没有原因，结果是否还会发生
步骤3: 充分性检查  → 有原因，结果是否一定发生
步骤4: 直接性检查  → 是否有中间事件
步骤5: 混杂因素    → 是否有共同原因
步骤6: 证据强度    → 证据是否充分
步骤7: 机制解释    → 是否有合理机制
```

#### KG Reasoner（core/kg_reasoner.py）

基于内存邻接表的链式推理器，在 CausalEngine 初始化时自动加载：

**数据结构**：
- `forward_adj`: Dict[str, List[ChainLink]] — 前向邻接表
- `backward_adj`: Dict[str, List[ChainLink]] — 反向邻接表
- `entity_map`: Dict[str, Tuple[str, str]] — 名称→(id, traditions)

**核心方法**：
- `load_graph()` — 从 entity_relations + unified_entities 加载到内存
- `trace_forward(name, max_depth)` — DFS 前向追踪因果链
- `trace_backward(name, max_depth)` — DFS 反向追溯原因
- `trace_between(src, tgt, max_depth)` — 双向 BFS 查找路径
- `discover_transitive(min_conf, max_len)` — 批量传递性推理

**传递规则**：
```python
TRANSMITTABLE = {
    "causes":    {"causes", "enables"},   # causes 可传播
    "enables":   {"enables", "causes"},   # enables 可传播
    "correlates": set(),                   # correlates 阻断
    "prevents":  {"prevents"},             # prevents 取反
}
```

**置信度衰减**：
```
chain_conf = ∏(link.conf) × 0.92^(depth-1)
上限: 0.95
最低阈值: 0.40
```

**跨典籍检测**：检查链路中的实体是否属于不同 traditions

### 2. 存储层（storage/）

#### PostgreSQLStorage

统一存储实现，集成三大 PostgreSQL 扩展：

| 扩展 | 用途 | 关键配置 |
|------|------|---------|
| Apache AGE | 图数据库 | causal_graph |
| pgvector | 向量搜索 | 1024d, HNSW(m=16) |
| FTS | 全文搜索 | tsvector/tsquery |

**数据库表结构**（public schema）：

```sql
-- 知识条目（原始提取结果）
knowledge (
    id, entity_id, entity, knowledge_type,
    description, cause, effect, relation_type,
    confidence, sources, traditions,
    embedding vector(1024)    -- pgvector
)

-- 知识级关系（原始）
relations (
    id, source_knowledge_id, target_knowledge_id,
    relation_type, confidence, evidence
)

-- 统一实体（对齐后）
unified_entities (
    entity_id, canonical_name, entity_type,
    traditions, sources,          -- JSONB, 典籍来源信息
    embedding vector(1024)
)

-- 实体级关系（增强后）
entity_relations (
    source_entity_id, target_entity_id,
    relation_type, confidence,
    evidence_count               -- 聚合的证据数
)
```

**索引**：
```sql
-- HNSW 向量索引（语义搜索）
CREATE INDEX ON unified_entities
    USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64);

-- B-tree 索引（关系查询）
CREATE INDEX ON entity_relations (source_entity_id);
CREATE INDEX ON entity_relations (target_entity_id);
CREATE INDEX ON entity_relations (relation_type);
```

#### StorageInterface（storage_interface.py）

抽象接口，定义核心数据模型：

```python
@dataclass
class EventData:
    id: str
    name: str
    timestamp: Optional[float]
    description: Optional[str]
    ...

@dataclass
class CausalRelation:
    id: str
    cause_id: str
    effect_id: str
    relation_type: str
    confidence: float
    ...
```

### 3. 数据处理层

#### 知识提取（scripts/extract_knowledge.py）

使用 LLM 从任意文本中提取因果知识：

```
输入: 古籍 JSON 文件
  ↓
LLM 提取 (DeepSeek / SiliconFlow)
  ↓
输出: knowledge 条目 (含 cause, effect, relation_type, confidence)
  ↓
嵌入计算 (BGE-large-zh-v1.5, 1024d)
  ↓
写入 knowledge 表
```

#### 实体对齐（scripts/_entity_alignment.py）

将知识条目中的实体统一：

```
Phase 1: 名称分组
  同名实体 → 同一 entity_id
  
Phase 2: 语义合并
  不同名但 embedding 相似度 ≥ 0.80 → 合并
  
Phase 3: 写入 unified_entities
  每个 unified entity 包含 traditions, sources 元数据
```

#### 关系增强（scripts/_relation_enhancement.py）

将知识级关系提升为实体级关系：

```
输入: relations (知识级, 8577条)
  ↓
映射: source_knowledge_id → source_entity_id
  ↓
去重: 同一 (src, tgt, type) 三元组合并
  ↓
聚合: confidence = mean, evidence_count = count
  ↓
输出: entity_relations (实体级, 8522条)
```

### 4. 领域适配器（adapters/）

```
DomainAdapter (抽象基类)
├── HistoryAdapter           # 历史领域
└── NaturalScienceAdapter    # 自然科学领域
```

每个适配器负责：
- 数据预处理（将领域数据转为 EventData/CausalRelation）
- 证据质量评估（不同领域的证据权重不同）
- 结果解释（将推断结果转为领域语言）

### 5. 方法论（methods/）

- **LancetMethod** — 柳叶刀方法，将复杂推断分解为分层子任务
- **IterativeWorkflow** — 迭代工作流，多轮验证提升准确度

### 6. LLM 集成（llm/）

```
LLMProvider (抽象基类)
├── OpenAIProvider     # GPT-4 / GPT-3.5
├── ClaudeProvider     # Anthropic Claude
└── OllamaProvider     # 本地模型
```

### 7. 编排器（orchestrator.py）

LLMOrchestrator 智能调度流程：

```
用户输入 → 意图理解 → 数据准备 → 参数选择 → 因果推断 → 结果解释 → 返回
```

### 8. 古籍文献管理（books/）

```
BookManager → PostgreSQLBookStorage → books schema
├── Book: id, title, author, dynasty, category
└── BookSection: id, book_id, title, content, order
```

支持十藏分类、全文搜索、批量导入。

---

## 数据流

### 完整处理链

```
任意文本 (当前: 166部古籍 JSON)
    │
    │ scripts/extract_knowledge.py
    │ LLM: DeepSeek / SiliconFlow
    ▼
knowledge 表 (19,908条)
    │ 每个 entity 有 1024d 嵌入 (BGE-large-zh-v1.5)
    │
    │ scripts/_entity_alignment.py
    │ 名称分组 + 嵌入相似度 ≥0.80
    ▼
unified_entities 表 (18,573个)
    │ 含 traditions, sources 元数据
    │
    │ scripts/_relation_enhancement.py
    │ 知识级→实体级, 去重+聚合
    ▼
entity_relations 表 (8,522条)
    │ causes(3782) / enables(2491) / correlates(2126) / prevents(178)
    │
    │ KG Reasoner (自动加载)
    │ DFS 链式推理 + 传递性发现
    ▼
运行时推理结果:
    - trace_chain(): 因果链追踪
    - find_chain_between(): 路径查找
    - discover_relations(): 1872条隐含关系
```

### 查询流

```
用户查询 "格物的因果链"
    │
    ▼
CausalEngine.trace_chain("格物", "forward")
    │
    ▼
KG Reasoner 内存图 DFS
    │
    ▼
结果: 格物 → 致知 → 诚意 → 知行合一 (conf=0.680)
```

---

## 模块依赖关系

```
api/main.py
    └── orchestrator.py
        └── core/causal_engine.py
            ├── core/kg_reasoner.py
            │   └── storage/postgresql_storage.py
            ├── methods/lancet_method.py
            ├── methods/iterative_workflow.py
            └── adapters/domain_adapter.py

scripts/extract_knowledge.py
    └── storage/postgresql_storage.py

scripts/_entity_alignment.py
    └── storage/postgresql_storage.py

scripts/_relation_enhancement.py
    └── storage/postgresql_storage.py
```

---

## 关键设计决策

### 1. 为什么用内存邻接表而非图数据库查询？

KG Reasoner 将 18573 节点、8522 边加载到内存的 Python dict 中，而非用 Apache AGE 的 Cypher 查询。

原因：
- 数据量小（~2万节点），内存完全容纳
- DFS 链式推理在内存中比数据库查询快几个数量级
- 避免复杂的 Cypher 递归查询
- 初始化时一次性加载，运行时零 IO

### 2. 为什么实体对齐用两阶段？

名称分组 + 嵌入相似度，而非纯 LLM 判断：

- 名称分组：零成本，完全确定性（同名=同一实体）
- 嵌入相似度：低成本的语义判断（≥0.80 阈值经过验证）
- 避免 LLM 判断的成本和不稳定性

### 3. 为什么 KG Reasoner 自动加载？

CausalEngine 初始化时自动检测 PostgreSQLStorage 并加载：

- 链式推理是基础能力，不是高级功能
- 数据量小，加载耗时 < 1 秒
- 对 MemoryStorage 等其他存储无影响（静默跳过）

### 4. 传递规则的设计逻辑

```
causes → causes:   A导致B, B导致C → A导致C ✓
causes → enables:  A导致B, B使能C → A使能C ✓
enables → causes:  A使能B, B导致C → A导致C ✓
correlates → *:    相关不等于因果, 阻断传播 ✓
prevents → *:      A阻止B, B阻止C → A导致C (双重否定) ✓
```
