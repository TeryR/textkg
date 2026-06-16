# 搜索功能使用指南

**最后更新**: 2026-03-26  
**版本**: 1.0.0

---

## 📋 概述

搜索功能允许用户从知识库中快速查找相关事件，是 LLM 编排器自动准备数据的核心功能。

---

## 🎯 功能特性

### 1. 全文搜索

支持搜索：
- ✅ 事件名称
- ✅ 事件描述
- ✅ 事件地点
- ✅ 参与者

### 2. 智能排序

按相关性降序排列：
- 标题匹配（权重 3）
- 描述匹配（权重 2）
- 地点匹配（权重 1）
- 参与者匹配（权重 1）

### 3. 过滤功能

支持：
- ✅ 领域过滤（domain）
- ✅ 事件类型过滤（event_type）
- ✅ 结果数量限制（limit）

---

## 💻 使用示例

### 基础搜索

```python
from generic_causal_architecture.storage import MemoryStorage

# 创建存储
storage = MemoryStorage()
storage.initialize()

# 搜索关键词
results = storage.search_events("商鞅")

print(f"找到 {len(results)} 个结果")
for event in results:
    print(f"- {event.name}")
```

### 带过滤的搜索

```python
# 按类型过滤
results = storage.search_events(
    query="秦",
    event_type="military"  # 只搜索军事事件
)

# 按领域过滤
results = storage.search_events(
    query="革命",
    domain="history"  # 只搜索历史领域
)

# 限制结果数量
results = storage.search_events(
    query="变法",
    limit=10  # 最多返回 10 个结果
)
```

### 组合搜索

```python
# 复杂搜索：领域 + 类型 + 限制
results = storage.search_events(
    query="战争",
    domain="history",
    event_type="military",
    limit=20
)
```

---

## 🔧 LLM 编排器集成

搜索功能已自动集成到 LLM 编排器中：

```python
from generic_causal_architecture.orchestrator import LLMOrchestrator

# 初始化编排器
orchestrator = LLMOrchestrator(llm, causal_engine)

# 用户提问
response = await orchestrator.chat("分析商鞅变法的影响")

# 编排器自动：
# 1. 理解意图 → target="商鞅变法"
# 2. 搜索事件 → storage.search_events("商鞅变法")
# 3. 准备数据 → 获取相关事件
# 4. 因果推断 → engine.infer_causality(events)
# 5. 生成解释 → llm.chat(result)
```

### 工作流程

```
用户输入："分析商鞅变法的影响"
    ↓
意图识别：{"target": "商鞅变法", "type": "causal_analysis"}
    ↓
数据准备：storage.search_events("商鞅变法", limit=50)
    ↓
搜索到 5 个相关事件：
  1. 商鞅变法 (标题匹配)
  2. 秦统一六国 (描述匹配)
  3. ...
    ↓
因果推断：engine.infer_causality(events)
    ↓
LLM 解释：生成自然语言回答
    ↓
返回用户
```

---

## 📊 存储实现对比

### MemoryStorage

**特点**：
- 简单字符串匹配
- 大小写不敏感
- 适合开发和测试
- 不支持持久化

**使用场景**：
```python
from generic_causal_architecture.storage import MemoryStorage

storage = MemoryStorage()
results = storage.search_events("关键词")
```

### SQLiteStorage

**特点**：
- SQL LIKE 查询
- 支持持久化
- 适合中小规模数据
- 可升级到 FTS5 全文搜索

**使用场景**：
```python
from generic_causal_architecture.storage import SQLiteStorage

storage = SQLiteStorage(db_path="my_db.sqlite")
storage.initialize()
results = storage.search_events("关键词")
```

### PostgreSQLStorage（生产级）

**特点**：
- PostgreSQL 全文搜索（tsvector/tsquery）
- 高性能（索引支持）
- 相关性排序（ts_rank）
- 支持高亮显示（ts_headline）
- 回退机制（全文搜索失败 → LIKE 查询）

**使用场景**：
```python
from generic_causal_architecture.storage import PostgreSQLStorage

storage = PostgreSQLStorage(config)
storage.initialize()
results = storage.search_events("关键词")
```

---

## 🚀 性能优化

### PostgreSQL 全文搜索优化

#### 1. 创建 tsvector 列

```sql
-- 添加 tsvector 列
ALTER TABLE events 
ADD COLUMN name_tsv tsvector,
ADD COLUMN description_tsv tsvector;

-- 填充数据
UPDATE events SET 
    name_tsv = to_tsvector('simple', name),
    description_tsv = to_tsvector('simple', description);

-- 创建索引
CREATE INDEX idx_name_tsv ON events USING GIN(name_tsv);
CREATE INDEX idx_description_tsv ON events USING GIN(description_tsv);
```

#### 2. 触发器自动更新

```sql
-- 创建触发器
CREATE TRIGGER events_tsv_update
BEFORE INSERT OR UPDATE ON events
FOR EACH ROW EXECUTE FUNCTION
tsvector_update_trigger(
    name_tsv, 'pg_catalog.simple', name
);

CREATE TRIGGER events_desc_tsv_update
BEFORE INSERT OR UPDATE ON events
FOR EACH ROW EXECUTE FUNCTION
tsvector_update_trigger(
    description_tsv, 'pg_catalog.simple', description
);
```

---

## 📝 最佳实践

### 1. 搜索词选择

**推荐**：
- ✅ 使用关键词："商鞅"、"变法"
- ✅ 使用短语："秦统一六国"
- ✅ 使用地点："咸阳"

**不推荐**：
- ❌ 过长句子："我想知道商鞅在什么时候实施的变法"
- ❌ 停用词："的"、"了"、"在"

### 2. 结果数量

```python
# 推荐：限制结果数量
results = storage.search_events("秦", limit=50)

# 不推荐：不限制（可能返回过多）
results = storage.search_events("秦")
```

### 3. 领域过滤

```python
# 推荐：指定领域提高准确性
results = storage.search_events("革命", domain="history")

# 不推荐：跨领域搜索（可能返回不相关结果）
results = storage.search_events("革命")
```

---

## 🧪 测试

### 运行测试

```bash
# 快速测试
python test_search_quick.py

# 完整测试（需要 pytest）
python -m pytest tests/test_search.py -v
```

### 测试覆盖

- ✅ 基础搜索
- ✅ 按名称搜索
- ✅ 按描述搜索
- ✅ 按地点搜索
- ✅ 类型过滤
- ✅ 领域过滤
- ✅ 结果数量限制
- ✅ 相关性排序
- ✅ 空查询处理

---

## 🔍 故障排查

### 问题 1: 搜索返回空结果

**可能原因**：
1. 关键词不存在
2. 领域/类型过滤太严格
3. 数据未正确导入

**解决方法**：
```python
# 1. 检查数据
all_events = storage.get_all_events()
print(f"总事件数：{len(all_events)}")

# 2. 放宽过滤
results = storage.search_events("关键词")  # 不过滤领域/类型

# 3. 尝试不同关键词
results = storage.search_events("同义词")
```

### 问题 2: 搜索结果太多

**解决方法**：
```python
# 1. 限制数量
results = storage.search_events("关键词", limit=10)

# 2. 添加过滤
results = storage.search_events(
    "关键词",
    domain="history",
    event_type="political"
)

# 3. 使用更具体的关键词
results = storage.search_events("商鞅变法")  # 而不是 "变法"
```

### 问题 3: PostgreSQL 全文搜索失败

**症状**：
```
全文搜索失败，回退到 LIKE 查询：column name_tsv does not exist
```

**原因**：tsvector 列未创建

**解决方法**：
```python
# 方法 1: 运行 SQL 脚本创建列和索引
storage.execute_sql("""
    ALTER TABLE events ADD COLUMN name_tsv tsvector;
    ALTER TABLE events ADD COLUMN description_tsv tsvector;
    CREATE INDEX idx_name_tsv ON events USING GIN(name_tsv);
""")

# 方法 2: 使用回退的 LIKE 查询（自动）
# PostgreSQLStorage 会自动回退到 LIKE 查询
```

---

## 📚 相关文档

- [存储指南](docs/STORAGE_GUIDE.md) - 存储系统详解
- [LLM 编排器指南](docs/LLM_ORCHESTRATOR_GUIDE.md) - LLM 编排器使用
- [PostgreSQL 部署](QUICKSTART_POSTGRESQL.md) - 数据库部署

---

## 🎯 下一步

搜索功能已完成，接下来：

1. ✅ **知识库搜索集成** - 已完成
2. 🔄 **数据导入工具** - 待实现
3. 🔄 **配置管理界面** - 待实现
4. 🔄 **Docker 部署** - 待实现
5. 🔄 **测试套件** - 待实现

---

**最后更新**: 2026-03-26  
**维护者**: Your Name
