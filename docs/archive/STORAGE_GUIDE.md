# 存储系统使用指南

## 概述

存储系统已经完成了！从现在开始，所有数据都通过**存储接口**管理，不再使用内存缓存。

## 核心设计

### 1. 存储接口（StorageInterface）

**位置**: `generic_causal_architecture/storage/storage_interface.py`

**说明**: 这是所有存储实现必须遵循的"合同"，定义了所有必需的方法。

**关键方法**:
- `add_event(event)`: 添加事件
- `get_event(event_id)`: 获取事件
- `add_causal_relation(relation)`: 添加因果关系
- `get_causal_path(source_id, target_id)`: 查找因果路径
- `get_influence_chain(event_id, direction)`: 获取影响链
- `save(filepath)` / `load(filepath)`: 持久化

### 2. 存储实现

#### MemoryStorage（内存存储）

**位置**: `generic_causal_architecture/storage/memory_storage.py`

**特点**:
- ✅ 极快（内存访问）
- ✅ 不需要数据库
- ✅ 适合开发和测试
- ❌ 需要手动保存（或启用 auto_save）
- ❌ 受内存大小限制

**使用场景**: 阶段 1-2，或小规模数据（<10 万事件）

#### SQLiteStorage（SQLite 存储）

**位置**: `generic_causal_architecture/storage/sqlite_storage.py`

**特点**:
- ✅ 自动持久化
- ✅ 支持中等规模（<1000 万事件）
- ✅ 支持 SQL 查询
- ❌ 比内存慢
- ❌ 有限并发

**使用场景**: 阶段 2-3，或需要持久化的场景

### 3. 配置管理

**位置**: `generic_causal_architecture/config/config.py`

**说明**: 所有配置都从 YAML 文件加载，不硬编码。

**配置文件**: `config/default.yaml`

## 快速开始

### 方式 1：从配置加载（推荐）

```python
from generic_causal_architecture.config import Config
from generic_causal_architecture.core import CausalEngine

# 从 YAML 文件加载配置
config = Config.from_yaml("config/default.yaml")

# 获取存储实例
storage = config.get_storage()
storage.initialize()

# 创建引擎
engine = CausalEngine(storage)
```

### 方式 2：直接创建

```python
from generic_causal_architecture.storage import MemoryStorage
from generic_causal_architecture.core import CausalEngine

# 创建内存存储
storage = MemoryStorage(auto_save=True)
storage.initialize()

# 创建引擎
engine = CausalEngine(storage)
```

## 使用示例

### 添加事件

```python
from generic_causal_architecture.storage import EventData

event = EventData(
    id="e1",
    name="武昌起义",
    timestamp=1911,  # 可以是 int（明确时间）或 dict（模糊时间）
    location="武汉",
    event_type="military",
    description="1911 年 10 月 10 日，武昌起义爆发",
    evidence_sources=["史料记载", "学者研究"]
)

storage.add_event(event)
```

### 添加因果关系

```python
from generic_causal_architecture.storage import CausalRelation

relation = CausalRelation(
    source_id="e1",
    target_id="e2",
    relation_type="causes",  # causes, enables, prevents 等
    confidence=0.95,  # 0-1
    evidence=["史料记载"],
    reasoning_steps=[{"step": 1, "description": "..."}]
)

storage.add_causal_relation(relation)
```

### 查询事件

```python
# 获取单个事件
event = storage.get_event("e1")

# 获取所有事件
all_events = storage.get_all_events()

# 按时间范围查询
events = storage.query_events_by_time(1900, 1920)

# 按类型查询
events = storage.query_events_by_type("military")
```

### 因果推断

```python
# 查找因果路径
path = storage.get_causal_path("e1", "e2")
# 返回：["e1", "e2"]

# 获取影响链（下游）
chain = storage.get_influence_chain("e1", direction='forward')

# 获取影响链（上游）
chain = storage.get_influence_chain("e2", direction='backward')

# 使用引擎推断
causal_network = engine.get_causal_network()
```

### 保存和加载

```python
# 保存（内存存储）
storage.save("data/my_data.pkl")

# 加载
storage.load("data/my_data.pkl")

# SQLite 自动保存，不需要手动调用
```

## 配置文件说明

### config/default.yaml

```yaml
# 存储配置
storage:
  storage_type: memory  # memory 或 sqlite
  storage_path: data/causal.db  # SQLite 数据库路径
  auto_save: false  # 内存存储是否自动保存

# 因果推断配置
causal:
  temporal_threshold: 100.0  # 时序阈值（年）
  confidence_threshold: 0.85  # 置信度阈值
  max_path_length: 15  # 最大因果路径长度
  enable_temporal_check: true
  enable_sufficiency_check: true
  enable_directness_check: true

# 大模型配置
llm:
  model_id: gemini-2.0-flash
  temperature: 0.3
  max_tokens: 4096

# 分层调用配置
layer:
  l1_enabled: true
  l2_enabled: true
  l3_enabled: true
  l4_enabled: true
  l4_budget_per_request: 1.0
  l4_daily_budget: 100.0
```

### config/development.yaml

开发环境配置（不要提交到版本控制）：
- 启用 auto_save
- 降低 confidence_threshold
- 启用 debug 模式

## 最佳实践

### 1. 使用配置加载

```python
# ✅ 推荐：从配置加载
config = Config.from_yaml("config/default.yaml")
storage = config.get_storage()

# ❌ 不推荐：硬编码
storage = MemoryStorage()
```

### 2. 启用自动保存（开发时）

```python
# 开发时：启用自动保存
storage = MemoryStorage(auto_save=True)

# 生产时：手动保存
storage = MemoryStorage(auto_save=False)
# ... 操作 ...
storage.save("data/final.pkl")
```

### 3. 使用事件 ID 规范

```python
# ✅ 推荐：使用有意义的 ID
event = EventData(id="ww2_start_1939", ...)

# ❌ 不推荐：随机 ID
event = EventData(id="e12345", ...)
```

### 4. 添加证据来源

```python
# ✅ 推荐：添加证据
event = EventData(
    id="e1",
    name="事件",
    evidence_sources=["史料 A", "史料 B", "学者研究 C"]
)

# ❌ 不推荐：没有证据
event = EventData(
    id="e1",
    name="事件"
)
```

### 5. 检查置信度

```python
# ✅ 推荐：检查置信度
confidence = engine.get_causal_confidence(event_a, event_b)
if confidence >= 0.8:
    print("高置信度因果关系")

# ❌ 不推荐：只看布尔值
has_causality = engine.infer_causality(event_a, event_b)
```

## 性能建议

### 内存存储

- **适合**: <10 万事件
- **内存使用**: 约 1MB/万事件
- **速度**: 极快（内存访问）

### SQLite 存储

- **适合**: <1000 万事件
- **文件大小**: 约 10MB/万事件
- **速度**: 快（有索引）

### 优化建议

1. **批量添加**: 一次性添加多个事件，而不是逐个添加
2. **使用索引**: SQLite 会自动创建索引
3. **定期清理**: 删除不需要的数据
4. **分页查询**: 大量数据时使用分页

## 常见问题

### Q: 我应该用哪种存储？

**A**: 
- 开发/测试：MemoryStorage（快速）
- 小规模数据（<10 万）：MemoryStorage
- 中等规模（10 万 -1000 万）：SQLiteStorage
- 大规模（>1000 万）：需要 Neo4j（未来实现）

### Q: 数据会丢失吗？

**A**:
- MemoryStorage: 需要手动保存（或启用 auto_save）
- SQLiteStorage: 自动保存，不会丢失

### Q: 如何迁移数据？

**A**:
```python
# 从内存迁移到 SQLite
memory = MemoryStorage()
memory.load("data/old.pkl")

sqlite = SQLiteStorage(db_path="data/new.db")
sqlite.initialize()

for event in memory.get_all_events():
    sqlite.add_event(event)

for relation in memory.get_all_relations():
    sqlite.add_causal_relation(relation)
```

### Q: 配置文件在哪里？

**A**: `config/default.yaml`（生产）和 `config/development.yaml`（开发）

### Q: 如何修改配置？

**A**: 编辑 YAML 文件，然后重新加载：
```python
config = Config.from_yaml("config/default.yaml")
```

## 下一步

1. **阅读示例**: `examples/storage_example.py`
2. **运行测试**: `python examples/storage_example.py`
3. **开始开发**: 使用存储系统构建你的应用

## 总结

**核心要点**:
1. ✅ 存储接口已定义（不变）
2. ✅ 两种实现可用（MemoryStorage/SQLiteStorage）
3. ✅ 配置系统完善（无硬编码）
4. ✅ CausalEngine 已更新（使用存储接口）
5. ✅ 文档和示例齐全

**从现在开始**:
- 所有数据通过存储接口管理
- 不再使用内存缓存
- 配置从 YAML 文件加载
- 可以无缝切换存储实现

**未来扩展**:
- Neo4j 存储（大规模）
- 分布式存储（超大规模）
- 缓存层（性能优化）
