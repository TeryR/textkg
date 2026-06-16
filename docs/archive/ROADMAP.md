# 开发路线图

**最后更新**: 2026-04-02

---

## 当前状态

### 已完成

#### Phase 1: 底层架构
```
✅ CausalEngine（因果推断引擎 + 七步检验）
✅ KG Reasoner（链式推理 + 传递性发现）
✅ PostgreSQLStorage（AGE + pgvector + FTS）
✅ MemoryStorage / SQLiteStorage
✅ StorageInterface 抽象接口
✅ LLMOrchestrator（LLM 编排器）
✅ LLMProvider（OpenAI / Claude / Ollama）
✅ 领域适配器框架（History / NaturalScience）
✅ 方法论（LancetMethod / IterativeWorkflow）
✅ 配置管理系统
```

#### Phase 2: 数据处理
```
✅ 知识提取流水线（LLM 提取 → 166 部古籍 → 19,908 条知识）
✅ 嵌入计算（BGE-large-zh-v1.5, 1024d, pgvector HNSW 索引）
✅ 实体对齐（名称分组 + 语义相似度 → 18,573 统一实体）
✅ 关系增强（知识级→实体级 → 8,522 条关系）
✅ 语义搜索（pgvector + 全文搜索）
✅ 古籍文献管理（十藏分类、Book/BookSection、批量导入）
```

#### Phase 3: 推理能力
```
✅ 因果链追踪（DFS 前向/后向，max_depth=6）
✅ 路径查找（两概念间多路径）
✅ 传递性推理（1,872 条隐含关系发现）
✅ 跨典籍检测（106 条跨典籍发现）
✅ 置信度衰减（∏conf × 0.92^depth，上限 0.95）
✅ 传递规则（causes/enables 传播，correlates 阻断，prevents 取反）
✅ KG Reasoner 自动加载（PostgreSQLStorage 时自动初始化）
```

---

## 进行中 / 近期

### Phase 4: 数据深化

```
⬜ 传递性关系持久化（is_inferred 字段）
⬜ 跨典籍检测增强（sources 字段替代 traditions）
⬜ 查询 API 集成链式推理
⬜ 更多古籍导入（儒藏四书、语录等）
```

---

## 中期计划

### Phase 5: 模拟与产品化

```
⬜ 多 Agent 模拟器实现
    - Agent 定义（基于 unified_entities）
    - 因果传播机制（基于 entity_relations）
    - 时间步进模拟
    - 结果可视化

⬜ 垂直领域深化
    - 历史判例推断
    - 游戏世界模拟
    - 法律案件辅助

⬜ 用户界面
    - Web 因果链可视化
    - 交互式探索工具
```

---

## 远期计划

### Phase 6: 产品化

```
⬜ 因果推断引擎产品化
⬜ 多语言支持
⬜ 性能优化（增量加载、并行推理）
⬜ 嵌入模型升级评估
```

---

## 里程碑

| 里程碑 | 时间 | 状态 |
|--------|------|------|
| M1 核心架构 | 2026-02 | ✅ |
| M2 存储层 | 2026-02 | ✅ |
| M3 因果引擎 | 2026-03 | ✅ |
| M4 领域适配 | 2026-03 | ✅ |
| M5 LLM 编排 | 2026-03 | ✅ |
| M6 数据处理 | 2026-03 | ✅ |
| M7 实体对齐 | 2026-03 | ✅ |
| M8 链式推理 | 2026-04 | ✅ |
| M9 数据深化 | - | ⬜ |
| M10 模拟器 | - | ⬜ |
| M11 产品化 | - | ⬜ |
