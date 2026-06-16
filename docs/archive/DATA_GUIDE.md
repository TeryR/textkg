# 数据指南 - 数据准备和导入

**最后更新**: 2026-03-26  
**版本**: 1.0.0

---

## 🎯 核心概念

### 我们不提供数据

**Generic Causal Architecture 是"锅"，不是"菜"**。

我们提供：
- ✅ 因果推断引擎（处理数据的能力）
- ✅ 存储系统（存储数据的能力）
- ✅ 导入工具（导入数据的能力）

你需要自己准备：
- ❌ 数据（你自己的"食材"）

---

## 📥 数据来源

### 方式 1: 手动创建

适合少量事件或测试：

```python
from generic_causal_architecture.storage import EventData

events = [
    EventData(
        id="shangyang_reform",
        name="商鞅变法",
        timestamp={"year": -356},
        location="秦国",
        event_type="改革",
        description="商鞅在秦国推行变法"
    ),
]
```

### 方式 2: CSV 文件导入

适合大量历史事件：

```bash
# 使用 CLI 导入
python -m generic_causal_architecture.cli.import \
    --source csv \
    --file events.csv \
    --domain history
```

CSV 格式：

```csv
id,name,timestamp,location,event_type,description
shangyang_reform,商鞅变法,-356,秦国,改革,商鞅在秦国推行变法
qin_unification,秦统一六国,-221,咸阳,统一,秦始皇统一六国
```

### 方式 3: JSON 文件导入

适合复杂结构：

```python
from generic_causal_architecture.importers import JSONImporter

importer = JSONImporter('events.json')
events = importer.import_data()
```

JSON 格式：

```json
[
    {
        "id": "shangyang_reform",
        "name": "商鞅变法",
        "timestamp": {"year": -356},
        "location": "秦国",
        "event_type": "改革",
        "description": "商鞅在秦国推行变法"
    }
]
```

### 方式 4: 第三方 API

适合自动化数据获取：

```bash
# 使用 CLI 从 shiji-kb 导入
python -m generic_causal_architecture.cli.import \
    --source shijikb \
    --query "秦朝历史事件" \
    --domain history
```

---

## 📋 事件数据结构

### EventData 字段

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `id` | string | ✅ | 唯一标识符 |
| `name` | string | ✅ | 事件名称 |
| `timestamp` | dict/string/int | ✅ | 时间戳 |
| `location` | string | ❌ | 地点 |
| `event_type` | string | ❌ | 事件类型 |
| `description` | string | ❌ | 详细描述 |
| `participants` | list | ❌ | 参与者 |
| `domain` | string | ❌ | 领域标签 |
| `metadata` | dict | ❌ | 额外元数据 |

### 时间戳格式

支持多种格式：

```python
# 1. 完整时间（dict）
timestamp = {"year": 1911, "month": 10, "day": 10}

# 2. 年份（int）
timestamp = 1911

# 3. 公元前年份（负数）
timestamp = -221

# 4. ISO 字符串
timestamp = "1911-10-10"

# 5. 相对时间
timestamp = {"era": "三国", "order": 1}
```

---

## 🔧 数据导入工具

### CLI 使用

```bash
# CSV 导入
python -m generic_causal_architecture.cli.import \
    --source csv \
    --file events.csv \
    --domain history \
    --dry-run                    # 试运行，不实际导入

# JSON 导入
python -m generic_causal_architecture.cli.import \
    --source json \
    --file events.json \
    --domain economics

# API 导入
python -m generic_causal_architecture.cli.import \
    --source shijikb \
    --query "重要历史事件" \
    --domain history
```

### Python API 使用

```python
from generic_causal_architecture.importers import CSVImporter, JSONImporter
from generic_causal_architecture.storage import PostgreSQLStorage
from generic_causal_architecture.config import Config

# 1. 初始化
config = Config.from_yaml("config.yaml")
storage = PostgreSQLStorage(config)
storage.initialize()

# 2. 创建导入器
importer = CSVImporter('events.csv')

# 3. 导入数据
events = importer.import_data()

# 4. 存储到数据库
storage.add_events(events)

print(f"成功导入 {len(events)} 个事件")
```

---

## 🧹 数据清洗

### 自动清洗

导入工具会自动：

- ✅ 去除空白字符
- ✅ 验证必填字段
- ✅ 格式化时间戳
- ✅ 去重（根据 id）

### 手动清洗示例

```python
from generic_causal_architecture.storage import EventData

def clean_event_data(raw_data: dict) -> EventData:
    """清洗事件数据"""
    return EventData(
        id=raw_data['id'].strip().lower(),
        name=raw_data['name'].strip(),
        timestamp=normalize_timestamp(raw_data.get('timestamp')),
        location=raw_data.get('location', '').strip() or None,
        event_type=raw_data.get('event_type', '').strip() or None,
        description=raw_data.get('description', '').strip() or None,
        participants=[p.strip() for p in raw_data.get('participants', [])],
    )

def normalize_timestamp(ts):
    """标准化时间戳"""
    if isinstance(ts, str):
        # 解析 ISO 格式
        if '-' in ts:
            parts = ts.split('-')
            return {"year": int(parts[0]), "month": int(parts[1])}
    return ts
```

---

## 📊 数据验证

### 验证规则

| 规则 | 说明 | 示例 |
|------|------|------|
| id 必填 | 唯一标识符不能为空 | `"id": "event_001"` |
| name 必填 | 事件名称不能为空 | `"name": "商鞅变法"` |
| timestamp 必填 | 时间戳不能为空 | `"timestamp": -356` |
| id 唯一 | 不能重复 | 每个 id 只出现一次 |

### 验证示例

```python
from generic_causal_architecture.importers.base import validate_event

# 验证单个事件
errors = validate_event(event_data)

if errors:
    print("验证失败：")
    for error in errors:
        print(f"  - {error}")
else:
    print("验证通过")
```

---

## 💾 数据存储

### 存储后端

| 后端 | 适用场景 | 说明 |
|------|----------|------|
| **MemoryStorage** | 测试、小规模 | 内存存储，重启丢失 |
| **SQLiteStorage** | 开发、小规模 | 单文件，无需配置 |
| **PostgreSQLStorage** | 生产、大规模 | 需要 PostgreSQL |

### 选择存储后端

```python
from generic_causal_architecture.config import Config

# 测试环境 - 内存存储
config = Config()
config.storage.storage_type = "memory"

# 开发环境 - SQLite
config = Config()
config.storage.storage_type = "sqlite"
config.storage.database_url = "sqlite:///dev.db"

# 生产环境 - PostgreSQL
config = Config()
config.storage.storage_type = "postgresql"
config.storage.database_url = "postgresql://user:pass@host/db"
```

---

## 🎯 最佳实践

### 1. 数据准备

```python
# ✅ 推荐：预先准备好完整的事件数据
events = [
    EventData(
        id="unique_id",
        name="事件名称",
        timestamp={"year": 2000},
        location="地点",
        event_type="类型",
        description="描述",
    )
]

# ❌ 避免：临时创建事件
# 每次运行都创建，效率低
```

### 2. 数据导入

```python
# ✅ 推荐：使用批量导入
importer = CSVImporter('large_file.csv')
events = importer.import_data()
storage.add_events(events)  # 一次添加所有

# ❌ 避免：逐个添加
for event in events:
    storage.add_event(event)  # 效率低
```

### 3. 数据验证

```python
# ✅ 推荐：导入前验证
importer = CSVImporter('events.csv')
events = importer.import_data()

errors = validate_events(events)
if errors:
    print("数据有问题：", errors)
    exit(1)

# 验证通过后再导入
storage.add_events(events)
```

---

## 📁 示例数据

### 历史事件示例

```csv
id,name,timestamp,location,event_type,description,domain
wuchang_uprising,武昌起义,"{""year"": 1911, ""month"": 10, ""day"": 10}",武昌,革命,辛亥革命爆发,history
qing_dynasty_end,清朝灭亡,"{""year"": 1912, ""month"": 2, ""day"": 12}",北京,政权更迭,宣统帝退位,history
```

### 经济事件示例

```csv
id,name,timestamp,location,event_type,description,domain
fed_rate_hike_2023,美联储加息2023,"{""year"": 2023, ""month"": 3}",美国,货币政策,加息25个基点,economics
inflation_drop_2023,通胀下降2023,"{""year"": 2023, ""month"": 6}",美国,经济指标,CPI同比下降至3%,economics
```

---

## 🔗 相关文档

- [用户指南](USER_GUIDE.md) - 快速集成
- [存储指南](STORAGE_GUIDE.md) - 存储系统详解
- [LLM 编排器指南](LLM_ORCHESTRATOR_GUIDE.md) - LLM 使用

---

## ❓ 常见问题

### Q1: 没有数据怎么办？

**A**: 你可以：
1. 手动创建少量测试数据
2. 从公开数据集获取（如维基百科历史事件）
3. 使用第三方 API（如 shiji-kb）

### Q2: 数据量很大怎么办？

**A**: 
1. 使用 PostgreSQL 存储
2. 使用批量导入（`add_events` 而不是 `add_event`）
3. 考虑数据分片

### Q3: 数据格式不对怎么办？

**A**: 
1. 使用导入器的验证功能
2. 参考上面的数据清洗示例
3. 查看错误信息，按提示修复

### Q4: 如何更新已有数据？

**A**: 
```python
# 删除旧事件
storage.delete_event(event_id)

# 添加新事件
storage.add_event(new_event)
```

---

## 📞 需要帮助？

- 📖 查看 [用户指南](USER_GUIDE.md)
- 🐛 报告 [Issues](https://github.com/your-org/generic-causal-architecture/issues)
