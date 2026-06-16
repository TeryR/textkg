# 用户指南 - 5 分钟快速集成

**最后更新**: 2026-03-26  
**版本**: 1.0.0  
**目标读者**: 开发者、研究者、企业用户

---

## 📋 本指南适合谁

✅ **你想在自己的应用中使用因果推断能力**  
✅ **你不需要了解底层实现细节**  
✅ **你想快速上手（5-10 分钟）**

---

## 🚀 快速开始

### Step 1: 安装（1 分钟）

```bash
pip install generic-causal-architecture
```

### Step 2: 配置 LLM（2 分钟）

**方式 1: 环境变量（推荐）**

```bash
# OpenAI
export OPENAI_API_KEY=sk-...

# 或 Claude
export ANTHROPIC_API_KEY=...

# 或本地模型（Ollama）
# 无需 API Key，本地运行
```

**方式 2: 配置文件**

创建 `config.yaml`：

```yaml
llm:
  provider: openai  # 或 claude, ollama
  model: gpt-4
  api_key: sk-...
  temperature: 0.7
  max_tokens: 4096
```

### Step 3: 准备数据（2 分钟）

**我们不提供数据**，你需要自己准备。

#### 方式 1: 手动创建事件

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
    EventData(
        id="qin_unification",
        name="秦统一六国",
        timestamp={"year": -221},
        location="中国",
        event_type="统一",
        description="秦始皇统一六国"
    ),
]
```

#### 方式 2: 从 CSV 导入

```python
from generic_causal_architecture.importers import CSVImporter

importer = CSVImporter('your_events.csv')
events = importer.import_data()
```

CSV 格式示例：

```csv
id,name,timestamp,location,event_type,description
shangyang_reform,商鞅变法,-356,秦国，改革，商鞅在秦国推行变法
qin_unification,秦统一六国，-221，中国，统一，秦始皇统一六国
```

#### 方式 3: 从 JSON 导入

```python
from generic_causal_architecture.importers import JSONImporter

importer = JSONImporter('your_events.json')
events = importer.import_data()
```

### Step 4: 因果推断（1 分钟）

```python
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.config import Config

# 加载配置
config = Config.from_yaml("config.yaml")

# 初始化引擎
engine = CausalEngine(config)

# 因果推断
result = engine.infer_causality(events)

# 查看结果
for relation in result.relations:
    print(f"{relation.source} → {relation.target}")
    print(f"置信度：{relation.confidence:.2f}")
    print(f"方法：{relation.method}")
```

### Step 5: 使用 LLM 编排器（可选）

```python
from generic_causal_architecture.orchestrator import LLMOrchestrator

# 初始化编排器
orchestrator = LLMOrchestrator.from_config("config.yaml")

# 自然语言交互
response = await orchestrator.chat("分析秦朝灭亡的原因")
print(response.content)
```

---

## 📦 完整示例

### 示例 1: 历史分析

```python
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.storage import EventData, PostgreSQLStorage
from generic_causal_architecture.config import Config

# 1. 初始化
config = Config.from_yaml("config.yaml")
storage = PostgreSQLStorage(config)
storage.initialize()

# 2. 导入历史事件
events = [
    EventData(
        id="wuchang_uprising",
        name="武昌起义",
        timestamp={"year": 1911, "month": 10, "day": 10},
        location="武昌",
        event_type="革命"
    ),
    EventData(
        id="qing_dynasty_end",
        name="清朝灭亡",
        timestamp={"year": 1912, "month": 2, "day": 12},
        location="北京",
        event_type="政权更迭"
    ),
]

# 3. 存储事件
storage.add_events(events)

# 4. 因果推断
engine = CausalEngine(config)
result = engine.infer_causality(events)

# 5. 输出结果
print(f"发现 {len(result.relations)} 个因果关系")
for rel in result.relations:
    print(f"{rel.source} → {rel.target} (置信度：{rel.confidence:.2f})")
```

### 示例 2: 经济分析

```python
from generic_causal_architecture import CausalEngine
from generic_causal_architecture.storage import EventData

# 准备经济事件
events = [
    EventData(
        id="fed_rate_hike",
        name="美联储加息",
        timestamp={"year": 2023, "month": 3},
        event_type="货币政策",
        description="美联储加息 25 个基点"
    ),
    EventData(
        id="inflation_drop",
        name="通胀下降",
        timestamp={"year": 2023, "month": 6},
        event_type="经济指标",
        description="CPI 同比下降至 3%"
    ),
]

# 因果推断
engine = CausalEngine(config)
result = engine.infer_causality(events)

print(f"加息对通胀的影响置信度：{result.relations[0].confidence:.2f}")
```

### 示例 3: 集成到 Web 应用

```python
from fastapi import FastAPI
from generic_causal_architecture import CausalEngine

app = FastAPI()
engine = CausalEngine(config)

@app.post("/analyze")
async def analyze_causality(events: list[EventData]):
    """因果推断 API"""
    result = engine.infer_causality(events)
    return {
        "relations": [
            {
                "source": rel.source,
                "target": rel.target,
                "confidence": rel.confidence,
                "method": rel.method
            }
            for rel in result.relations
        ]
    }

# 运行
# uvicorn app:app --reload
```

---

## 🎯 下一步

### 深入使用

- **[存储指南](STORAGE_GUIDE.md)** - 了解不同存储后端
- **[LLM 编排器指南](LLM_ORCHESTRATOR_GUIDE.md)** - 高级 LLM 功能
- **[数据指南](DATA_GUIDE.md)** - 数据准备和导入

### 扩展功能

- **[领域适配器](../generic_causal_architecture/adapters/)** - 为你的领域创建适配器
- **[方法论](../generic_causal_architecture/methods/)** - 使用不同方法论
- **[API 参考](../generic_causal_architecture/api/)** - REST API 文档

---

## ❓ 常见问题

### Q1: 数据从哪来？

**A**: 我们不提供数据。你需要自己准备：
- 手动创建 EventData 对象
- 从 CSV/JSON 文件导入
- 从第三方 API 获取（如 shiji-kb）

### Q2: 需要部署数据库吗？

**A**: 不需要。默认使用内存存储，适合测试。

生产环境建议使用 PostgreSQL：

```python
from generic_causal_architecture.storage import PostgreSQLStorage

storage = PostgreSQLStorage(config)
storage.initialize()
```

### Q3: 支持哪些 LLM？

**A**: 支持：
- OpenAI (GPT-4, GPT-3.5)
- Claude (Anthropic)
- 本地模型（Ollama）

### Q4: 如何配置本地模型？

**A**: 使用 Ollama：

```yaml
llm:
  provider: ollama
  model: llama2
  api_base: http://localhost:11434
```

### Q5: 置信度如何计算？

**A**: 基于因果论七步检验法，每一步都有权重，综合计算得出。

---

## 🎯 总结

### 5 分钟集成流程

```
1. pip install (1 分钟)
2. 配置 LLM (2 分钟)
3. 准备数据 (2 分钟)
4. 因果推断 (1 分钟)
5. 完成！
```

### 核心代码

```python
from generic_causal_architecture import CausalEngine

engine = CausalEngine(config)
result = engine.infer_causality(events)
```

就这么简单！

---

## 📞 需要帮助？

- 📖 查看 [完整文档](../)
- 🐛 报告 [Issues](https://github.com/your-org/generic-causal-architecture/issues)
- 💬 联系 [GitHub Discussions](https://github.com/your-org/generic-causal-architecture/discussions)
