# 数据导入工具使用指南

**最后更新**: 2026-03-26  
**版本**: 1.0.0

---

## 📋 概述

数据导入工具提供 CLI 界面，支持从多种数据源导入事件数据到知识库：

- ✅ CSV 文件导入
- ✅ JSON 文件导入
- ✅ shiji-kb API 导入
- ✅ 数据验证和清洗
- ✅ 批量导入
- ✅ 试运行模式

---

## 🚀 快速开始

### 基础用法

```bash
# 导入 CSV 文件
python -m generic_causal_architecture.cli.import --source csv --file events.csv

# 导入 JSON 文件
python -m generic_causal_architecture.cli.import --source json --file events.json

# 从 shiji-kb API 导入
python -m generic_causal_architecture.cli.import --source shiji-kb --api-url http://localhost:8000/api
```

### 完整示例

```bash
# 导入 CSV，指定领域，显示详细信息
python -m generic_causal_architecture.cli.import \
    --source csv \
    --file historical_events.csv \
    --domain history \
    --verbose

# 试运行（不实际导入）
python -m generic_causal_architecture.cli.import \
    --source csv \
    --file events.csv \
    --dry-run

# 使用配置文件
python -m generic_causal_architecture.cli.import \
    --source csv \
    --file events.csv \
    --config config/production.yaml
```

---

## 📖 命令选项

| 选项 | 简写 | 说明 | 必填 |
|------|------|------|------|
| `--source` | - | 数据源类型（csv/json/shiji-kb） | ✅ |
| `--file` | `-f` | 输入文件路径 | CSV/JSON 源必填 |
| `--domain` | `-d` | 领域标签 | 可选 |
| `--config` | `-c` | 配置文件路径 | 默认：config/production.yaml |
| `--api-url` | - | shiji-kb API URL | shiji-kb 源必填 |
| `--api-key` | - | shiji-kb API Key | 可选 |
| `--batch-size` | - | 批量导入数量 | 默认：100 |
| `--dry-run` | - | 试运行模式 | 可选 |
| `--verbose` | `-v` | 详细输出 | 可选 |

---

## 📁 CSV 文件格式

### 标准格式

```csv
name,timestamp,location,event_type,description,participants,domain
商鞅变法，-356，秦国，political，商鞅在秦国实施的变法改革，商鞅;秦孝公，history
秦统一六国，-221，中国，military，秦始皇统一六国，建立秦朝，秦始皇，history
焚书坑儒，-213，咸阳，cultural，秦始皇焚毁书籍，坑杀儒生，秦始皇，history
```

### 字段说明

| 字段 | 必填 | 类型 | 说明 | 示例 |
|------|------|------|------|------|
| `name` | ✅ | 字符串 | 事件名称 | "商鞅变法" |
| `timestamp` | ✅ | 数字 | 时间戳（公元前为负数） | -356 |
| `location` | ❌ | 字符串 | 事件发生地点 | "秦国" |
| `event_type` | ❌ | 字符串 | 事件类型 | "political" |
| `description` | ❌ | 字符串 | 事件描述 | "商鞅在秦国实施的变法改革" |
| `participants` | ❌ | 字符串 | 参与者（分号分隔） | "商鞅;秦孝公" |
| `domain` | ❌ | 字符串 | 领域标签 | "history" |

### 注意事项

1. **必须使用英文逗号** `,` 分隔字段
2. **编码必须是 UTF-8**
3. **participants 用分号** `;` 分隔多个参与者
4. **timestamp 可以是负数**（表示公元前）

---

## 📄 JSON 文件格式

### 标准格式

```json
{
  "events": [
    {
      "name": "贞观之治",
      "timestamp": 627,
      "location": "唐朝",
      "event_type": "political",
      "description": "唐太宗李世民时期的盛世",
      "participants": ["李世民", "魏征", "房玄龄"],
      "metadata": {
        "domain": "history"
      }
    },
    {
      "name": "安史之乱",
      "timestamp": 755,
      "location": "唐朝",
      "event_type": "military",
      "description": "安禄山和史思明发动的叛乱",
      "participants": ["安禄山", "史思明", "唐玄宗"],
      "metadata": {
        "domain": "history"
      }
    }
  ]
}
```

### 简化格式（数组）

```json
[
  {
    "name": "事件 1",
    "timestamp": 1900
  },
  {
    "name": "事件 2",
    "timestamp": 1910
  }
]
```

### 字段说明

| 字段 | 必填 | 类型 | 说明 |
|------|------|------|------|
| `name` | ✅ | 字符串 | 事件名称 |
| `timestamp` | ✅ | 数字 | 时间戳 |
| `location` | ❌ | 字符串 | 地点 |
| `event_type` | ❌ | 字符串 | 类型 |
| `description` | ❌ | 字符串 | 描述 |
| `participants` | ❌ | 数组 | 参与者列表 |
| `metadata.domain` | ❌ | 字符串 | 领域 |

---

## 🌐 shiji-kb API 导入

### 基础用法

```bash
python -m generic_causal_architecture.cli.import \
    --source shiji-kb \
    --api-url http://localhost:8000/api \
    --api-key your_api_key
```

### API 要求

shiji-kb API 应该返回以下格式：

```json
{
  "events": [
    {
      "name": "事件名称",
      "timestamp": 123,
      "location": "地点",
      "event_type": "类型",
      "description": "描述"
    }
  ]
}
```

或

```json
{
  "data": [...]
}
```

或

```json
[...]
```

---

## 🔧 使用场景

### 场景 1：批量导入历史数据

```bash
# 导入 CSV 历史事件
python -m generic_causal_architecture.cli.import \
    --source csv \
    --file historical_events.csv \
    --domain history \
    --batch-size 50
```

### 场景 2：测试导入（不实际写入）

```bash
# 试运行，查看导入效果
python -m generic_causal_architecture.cli.import \
    --source csv \
    --file test_events.csv \
    --dry-run \
    --verbose
```

### 场景 3：从多个文件导入

```bash
# 导入 CSV
python -m generic_causal_architecture.cli.import \
    --source csv --file events_part1.csv --domain history

# 导入 JSON
python -m generic_causal_architecture.cli.import \
    --source json --file events_part2.json --domain history
```

### 场景 4：从 shiji-kb 同步数据

```bash
# 从云端 API 导入
python -m generic_causal_architecture.cli.import \
    --source shiji-kb \
    --api-url https://api.shiji-kb.com/v1 \
    --api-key $SHIJI_KB_API_KEY
```

---

## 🛠️ 数据验证和清洗

### 自动验证

导入器会自动验证：

1. **必填字段** - `name` 和 `timestamp` 必须存在
2. **时间戳格式** - 必须可以转换为数字
3. **数据完整性** - 检查是否有缺失字段

### 自动清洗

导入器会自动清洗：

1. **去除空白** - 字符串字段去除首尾空白
2. **转换时间戳** - 字符串时间戳转为数字
3. **participants 格式化** - CSV 的分号分隔字符串转为列表
4. **domain 处理** - CSV 的 `domain` 字段放入 `metadata.domain`

### 验证失败处理

```bash
# 详细输出查看验证失败原因
python -m generic_causal_architecture.cli.import \
    --source csv \
    --file events.csv \
    --verbose
```

输出示例：
```
2026-03-26 18:00:00 - WARNING - 缺少必填字段：timestamp
2026-03-26 18:00:00 - WARNING - 数据验证失败：{'name': '事件 1'}
```

---

## 📊 导入统计

导入完成后会显示统计信息：

```
✓ 已连接到存储：MemoryStorage
✓ 已创建导入器：csv

开始从 csv 导入数据...
2026-03-26 18:00:00 - INFO - 从 CSV 导入 3 个事件

✓ 成功导入 3 个事件

前 5 个事件预览：
  1. 商鞅变法 (时间：-356.0)
  2. 秦统一六国 (时间：-221.0)
  3. 焚书坑儒 (时间：-213.0)

正在导入到存储（批量大小：100）...
  ✓ 已导入 100/500 个事件
  ✓ 已导入 200/500 个事件
  ...

============================================================
✅ 导入完成！
  总事件数：500
  成功导入：498
  失败：2
============================================================
```

---

## ⚠️ 常见问题

### 问题 1：CSV 解析失败

**错误**：
```
UnicodeDecodeError: 'utf-8' codec can't decode bytes
```

**原因**：CSV 文件编码不是 UTF-8

**解决方法**：
```bash
# 用 Python 重新保存为 UTF-8
python -c "
import csv
with open('input.csv', 'r', encoding='gbk') as f1:
    with open('output.csv', 'w', encoding='utf-8', newline='') as f2:
        writer = csv.writer(f2)
        for row in csv.reader(f1):
            writer.writerow(row)
"
```

### 问题 2：字段分隔符错误

**错误**：
```
缺少必填字段：timestamp
```

**原因**：使用了中文逗号 `，` 而不是英文逗号 `,`

**解决方法**：
```bash
# PowerShell 替换
(Get-Content file.csv -Raw) -replace '，', ',' | Set-Content file.csv

# 或用 Python 重新创建
python -c "import csv; ..."  # 使用 csv.writer
```

### 问题 3：时间戳格式错误

**错误**：
```
无效的时间戳：unknown
```

**原因**：timestamp 字段不是数字

**解决方法**：
- 确保 CSV 中 timestamp 是数字：`-356` 而不是 `"公元前 356 年"`
- JSON 中 timestamp 也必须是数字类型

### 问题 4：导入后找不到数据

**原因**：使用了 `--dry-run` 模式

**解决方法**：
- 去掉 `--dry-run` 参数
- 检查存储类型（内存存储重启后数据会丢失）

---

## 🔐 安全建议

1. **API Key 保护**
   - 不要硬编码在命令行中
   - 使用环境变量：`--api-key $API_KEY`
   - 或使用配置文件

2. **数据备份**
   - 导入前备份现有数据
   - 使用 `--dry-run` 先测试

3. **批量大小**
   - 大数据集使用较小的 `--batch-size`
   - 避免内存溢出

---

## 📚 高级用法

### 自定义导入器

```python
from generic_causal_architecture.importers import DataImporter, EventData

class MyCustomImporter(DataImporter):
    def import_data(self, **kwargs):
        events = []
        # 自定义导入逻辑
        return events
    
    def validate(self, data):
        return 'name' in data and 'timestamp' in data

# 使用
importer = MyCustomImporter()
events = importer.import_data()
```

### 编程方式导入

```python
from generic_causal_architecture.importers import CSVImporter
from generic_causal_architecture.config import Config

# 加载配置
config = Config('config/production.yaml')
storage = config.get_storage()
storage.initialize()

# 导入数据
importer = CSVImporter('events.csv')
events = importer.import_data()

# 添加到存储
for event in events:
    storage.add_event(event)
```

---

## 📖 相关文档

- [存储指南](STORAGE_GUIDE.md) - 存储系统详解
- [配置指南](CONFIG_GUIDE.md) - 配置文件说明
- [搜索功能](SEARCH_FEATURE_GUIDE.md) - 搜索使用指南

---

## 🎯 下一步

数据导入工具已完成，接下来：

1. ✅ **CSV 导入** - 已完成
2. ✅ **JSON 导入** - 已完成
3. ✅ **shiji-kb 导入** - 已完成
4. ✅ **数据验证** - 已完成
5. 🔄 **配置管理界面** - 待实现
6. 🔄 **Docker 部署** - 待实现

---

**最后更新**: 2026-03-26  
**维护者**: Your Name
