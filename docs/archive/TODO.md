# 待实现功能清单

**最后更新**: 2026-04-02

---

## 高优先级

### 1. 传递性关系持久化

**状态**: 待实现

将 `discover_relations()` 发现的 1,872 条隐含关系写回 `entity_relations` 表：

- 新增 `is_inferred` 字段区分原始关系和推理关系
- 写入时附上 evidence_chain（推理路径）
- 去重：跳过已存在的关系
- 增量更新：新数据导入后只重新推理受影响的部分

### 2. 跨典籍检测增强

**状态**: 待实现

当前跨典籍检测仅用 `traditions` 字段，精度有限（只有 105 个多 tradition 实体）：

- 改用 `sources` 字段（具体到书名级别）
- 同一 tradition 内的不同书籍也算跨文本
- 预期：跨文本发现从 106 条大幅增加

### 3. 查询 API 集成链式推理

**状态**: 待实现

将 KG Reasoner 能力暴露到 `scripts/query_api.py`：

- `GET /chain?entity=格物&direction=forward` — 链追踪
- `GET /path?from=心即理&to=致良知` — 路径查找
- `GET /discover?min_confidence=0.55` — 隐含关系发现

---

## 中优先级

### 4. 多 Agent 模拟器实现

**状态**: 骨架已搭建

`simulation/multi_agent_simulator.py` 已有骨架，需要：

- Agent 定义（基于 unified_entities 的实体作为 Agent）
- 因果传播机制（基于 entity_relations 的关系类型）
- 时间步进模拟
- 结果可视化

### 5. 更多古籍导入

**状态**: 待导入数据已准备

`待导入知识/结构化输出/` 下有大量儒藏四书、语录待导入：

- 中庸、大学、孟子、论语各版本
- 传习录、二程遗书、呻吟语等
- 导入 → 提取 → 对齐 → 增强完整流程

### 6. 关系类型扩展

**状态**: 待讨论

当前 4 种关系类型可能不够：

- `implies`（蕴含）— 概念间的逻辑关系
- `requires`（前提）— 条件关系
- `results_in`（导致结果）— 更具体的结果关系
- 需要评估是否值得增加，以及传递规则如何扩展

---

## 低优先级

### 7. 嵌入模型升级

当前 BGE-large-zh-v1.5 (1024d)：
- 评估 bge-m3 等更新模型
- 考虑是否需要重算所有嵌入

### 8. 性能优化

- KG Reasoner 增量加载（数据更新后只重新加载变化部分）
- discover_transitive 并行化
- 大规模数据下的内存优化

### 9. 用户界面

- Web 界面（因果链可视化）
- 桌面客户端
- 交互式探索工具
