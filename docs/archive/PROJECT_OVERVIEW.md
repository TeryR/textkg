# Generic Causal Architecture - 项目总览

**最后更新**: 2026-04-02
**版本**: 3.0.0
**状态**: 核心功能已实现，持续迭代中

---

## 项目简介

**通用因果推断引擎** — 从任意文本中提取因果知识，构建因果图谱，进行链式推理和隐含关系发现。

> 古籍、哲学、经济学、法律文书... 任何文本都是燃料。引擎本身是通用的。
> 当前以 166 部古籍作为验证数据源，但架构设计为领域无关。

### 核心数据（当前数据源：166 部古籍）

| 指标 | 数值 |
|------|------|
| 已处理古籍 | 166 部 |
| 知识条目 | 19,908 条（含 1024 维嵌入） |
| 统一实体 | 18,573 个 |
| 实体关系 | 8,522 条 |
| 传递性推理发现 | 1,872 条（含 106 条跨典籍） |
| 关系类型 | causes(3782) / enables(2491) / correlates(2126) / prevents(178) |

### 设计原则

1. **因果优先** — 基于因果论七步检验法，质量 > 数量
2. **链式推理** — 传递性推理发现隐含因果关系
3. **实体对齐** — 名称分组 + 语义相似度，跨文本实体统一
4. **领域无关** — 通过适配器支持任意领域
5. **PostgreSQL 统一存储** — 关系数据 + 图数据 + 向量数据一体化

---

## 已完成功能

### 1. 数据处理流水线

完整的从任意文本到因果知识图谱的处理链：

```
任意文本 (当前: 166部古籍)
    │
    ▼  LLM 提取 (DeepSeek / SiliconFlow)
knowledge 表 (19,908 条, 含 1024d BGE-large-zh-v1.5 嵌入)
    │
    ▼  实体对齐 (名称分组 + 嵌入相似度 ≥0.80 自动合并)
unified_entities 表 (18,573 个, 含 traditions/sources 元数据)
    │
    ▼  关系增强 (知识级→实体级, 去重 + 置信度聚合)
entity_relations 表 (8,522 条, 4 种关系类型)
    │
    ▼  KG Reasoner (DFS 链式推理 + 传递性发现)
隐含关系发现 (1,872 条, 含 106 条跨典籍)
```

**处理脚本**：
- `scripts/extract_knowledge.py` — LLM 知识提取（支持并发）
- `scripts/_entity_alignment.py` — 实体对齐
- `scripts/_relation_enhancement.py` — 关系增强
- `scripts/semantic_dedup.py` — 语义去重

### 2. CausalEngine（因果推断引擎）

核心引擎，集成两个推理子系统：

**七步因果检验**（两事件推断）：
1. 时序检查 → 2. 必要性检查 → 3. 充分性检查 → 4. 直接性检查 → 5. 混杂因素检查 → 6. 证据强度检查 → 7. 机制解释检查

**KG Reasoner**（链式推理，自动加载）：
- `trace_chain(name, direction)` — 前向/后向因果链追踪
- `find_chain_between(src, tgt)` — 两概念间路径查找
- `discover_relations()` — 批量传递性推理发现

传递规则：
- causes / enables → 可传播
- correlates → 阻断传播
- prevents → 奇数次取反，偶数次恢复

置信度衰减：`conf = ∏(link.conf) × 0.92^(depth-1)`，上限 0.95

### 3. 存储层

PostgreSQL 统一存储，集成三大扩展：

| 扩展 | 用途 |
|------|------|
| Apache AGE | 图数据库，Cypher 查询 |
| pgvector | 1024 维向量搜索，HNSW 索引 |
| FTS | 全文搜索 |

数据库表结构（public schema）：
- `knowledge` — 19,908 条知识条目（含 entity_id 关联）
- `relations` — 8,577 条知识级关系（原始）
- `unified_entities` — 18,573 个对齐后实体（含 traditions, sources）
- `entity_relations` — 8,522 条实体级关系（增强后）

### 4. 语义搜索

基于 pgvector + HNSW 索引的语义相似度搜索：
- 嵌入模型：BGE-large-zh-v1.5（1024 维）
- 索引：HNSW (m=16, ef_construction=64)
- 支持查询：语义相似度、全文搜索、混合搜索

### 5. 古籍文献管理

- 十藏分类（佛藏/道藏/儒藏/医藏/诗藏/史藏/艺藏/易藏/子藏/集藏）
- 完整书籍结构（Book → BookSection）
- 批量导入、全文搜索、AI 辅助整理

### 6. LLM 编排器

智能调度因果推断和大模型：
- 意图理解 → 数据准备 → 参数选择 → 因果推断 → 结果解释
- 支持 OpenAI / Claude / Ollama / DeepSeek / SiliconFlow
- Token 用量统计、成本计算

### 7. 领域适配器

| 领域 | 适配器 | 状态 |
|------|--------|------|
| 历史 | HistoryAdapter | ✅ 已完成 |
| 自然科学 | NaturalScienceAdapter | ✅ 已完成 |
| 其他 | DomainAdapter 基类 | ✅ 可扩展 |

### 8. 方法论

- **LancetMethod** — 柳叶刀方法，分层任务分解
- **IterativeWorkflow** — 迭代工作流

---

## 架构设计

```
┌───────────────────────────────────────────────────────────────┐
│                        应用层                                  │
│  Web API (FastAPI)  │  CLI  │  查询脚本  │  分析平台           │
└───────────────────────────────────────────────────────────────┘
                               │
┌───────────────────────────────────────────────────────────────┐
│                      编排层                                    │
│  LLMOrchestrator  │  DomainAdapter  │  LLMProvider            │
└───────────────────────────────────────────────────────────────┘
                               │
┌───────────────────────────────────────────────────────────────┐
│                    CausalEngine 核心层                         │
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

## 项目结构

```
generic-causal-architecture/
├── generic_causal_architecture/        # 核心代码
│   ├── core/                           # 核心引擎
│   │   ├── causal_engine.py            # 因果推断引擎
│   │   └── kg_reasoner.py              # 知识图谱链式推理器
│   ├── storage/                        # 存储层
│   │   ├── storage_interface.py        # 抽象接口
│   │   ├── postgresql_storage.py       # PostgreSQL (AGE + pgvector)
│   │   ├── sqlite_storage.py           # SQLite
│   │   └── memory_storage.py           # 内存
│   ├── adapters/                       # 领域适配器
│   ├── methods/                        # 方法论
│   ├── llm/                            # LLM 集成
│   ├── knowledge/                      # 知识管理
│   ├── books/                          # 古籍文献管理
│   ├── graph/                          # 因果图 (Apache AGE)
│   ├── simulation/                     # 模拟 (骨架)
│   ├── integrations/                   # 第三方集成
│   ├── api/                            # Web API
│   ├── config/                         # 配置
│   └── orchestrator.py                 # LLM 编排器
│
├── scripts/                            # 数据处理脚本
│   ├── extract_knowledge.py            # 知识提取 (并发版)
│   ├── extract_knowledge_concurrent.py # 知识提取 (并发版)
│   ├── _entity_alignment.py            # 实体对齐
│   ├── _relation_enhancement.py        # 关系增强
│   ├── semantic_dedup.py               # 语义去重
│   ├── query_api.py                    # 查询 API
│   ├── query_causal.py                 # 因果查询
│   └── db_manager.py                   # 数据库管理
│
├── tests/                              # 测试
├── docs/                               # 文档
├── examples/                           # 示例
└── 待导入知识/                          # 待处理数据
```

---

## 技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| 数据库 | PostgreSQL (apache/age:latest) | Docker 容器 |
| 图数据库 | Apache AGE | Cypher 查询 |
| 向量搜索 | pgvector + HNSW | 1024 维嵌入 |
| 嵌入模型 | BGE-large-zh-v1.5 | SiliconFlow API |
| LLM | DeepSeek / SiliconFlow | 知识提取 |
| LLM | OpenAI / Claude / Ollama | 编排器 |
| ORM | SQLAlchemy | 连接池管理 |
| Web | FastAPI | REST API |
| 驱动 | pg8000 | PostgreSQL 驱动 |

---

## 使用场景

### 1. 因果链追踪

```python
engine = CausalEngine(storage)  # KG Reasoner 自动加载

# 追踪"格物"的因果链
chains = engine.trace_chain("格物", direction="forward")
# → 格物 → 致知 → 诚意 → 知行合一 (conf=0.680)

# 反向追溯"知行合一"
chains = engine.trace_chain("知行合一", direction="backward")
# → 心即理 → 知行合一 (conf=0.95)
```

### 2. 跨典籍发现

```python
# 发现跨典籍隐含关系
discovered = engine.discover_relations(min_confidence=0.55)
cross = [d for d in discovered if d["cross_text"]]
# → 理 --[enables]--> 德 (儒家→道家, conf=0.86)
# → 晁错削藩 --[causes]--> 七国之乱 (史藏)
```

### 3. 语义搜索

```python
results = storage.semantic_search("修身治国", top_k=10)
for r in results:
    print(f"{r['entity']} (similarity={r['similarity']:.3f})")
```

---

## 下一步计划

### 近期

- 将传递性发现的关系持久化到 entity_relations（is_inferred=true）
- 增强 cross-text 检测精度（使用 sources 字段而非仅 traditions）
- 将链式推理集成到查询 API

### 中期

- 多 Agent 模拟器实现（simulation/multi_agent_simulator.py）
- 垂直领域深化（历史判例推断、游戏世界模拟）
- 更多古籍导入与对齐

### 远期

- 因果推断引擎产品化
- 用户界面（Web / 桌面）
- 多语言支持
