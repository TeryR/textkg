# LLM 编排器使用指南

## 概述

LLM 编排器是连接用户、大模型和因果引擎的智能层。它自动完成：
1. **意图理解** - 理解用户想要什么
2. **数据准备** - 自动搜索和准备事件数据
3. **参数选择** - 根据场景自动选择推断参数
4. **因果推断** - 调用因果引擎
5. **结果解释** - 用自然语言解释技术结果
6. **上下文管理** - 维护多轮对话历史

## 核心设计原则

### 1. LLM 由用户配置

**我们不提供 LLM，只调用用户配置的 LLM**

```python
# 用户自己配置 API Key
from generic_causal_architecture.llm import create_llm_provider

llm = create_llm_provider({
    "provider": "openai",
    "api_key": "sk-...",  # 用户自己的 Key
    "model": "gpt-4"
})
```

**优势**：
- ✅ 零 LLM 成本 - 我们不承担 LLM 费用
- ✅ 灵活选择 - 用户自己决定用什么模型
- ✅ 隐私保护 - 可本地部署
- ✅ 专注核心 - 我们做好因果推断

### 2. 成本透明

实时统计 Token 用量和费用：

```python
response = await orchestrator.chat("分析秦朝灭亡的原因")
print(f"LLM 费用：${response.usage['cost_usd']}")
```

### 3. 支持多种 LLM

- **OpenAI** - GPT-4, GPT-3.5-Turbo
- **Claude** - Claude-3-Opus, Claude-3-Sonnet
- **Ollama** - 本地模型（免费）
- **兼容 OpenAI 的 API** - 零一万物、智谱等

---

## 快速开始

### 安装依赖

```bash
pip install generic-causal-architecture[llm]
```

### 配置 LLM

#### 方案 1: OpenAI

```bash
export OPENAI_API_KEY=sk-...
```

```python
from generic_causal_architecture.llm import create_llm_provider

llm = create_llm_provider({
    "provider": "openai",
    "model": "gpt-4"
})
```

#### 方案 2: Claude

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

```python
llm = create_llm_provider({
    "provider": "claude",
    "model": "claude-3-sonnet-20240229"
})
```

#### 方案 3: 本地 Ollama（免费）

```bash
# 1. 安装 Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# 2. 下载模型
ollama pull qwen:7b

# 3. 启动服务
ollama serve
```

```python
llm = create_llm_provider({
    "provider": "ollama",
    "model": "qwen:7b"
})
```

### 创建编排器

```python
from generic_causal_architecture import CausalEngine, Config
from generic_causal_architecture.orchestrator import LLMOrchestrator

# 1. 初始化因果引擎
config = Config.from_yaml("config.yaml")
engine = CausalEngine(config=config)

# 2. 创建编排器
orchestrator = LLMOrchestrator(
    llm_provider=llm,
    causal_engine=engine
)

# 3. 开始对话
response = await orchestrator.chat("分析秦朝灭亡的原因")
print(response.content)
```

---

## 使用方式

### 方式 1: Python SDK

```python
from generic_causal_architecture.orchestrator import LLMOrchestrator

# 单轮对话
response = await orchestrator.chat("分析秦朝灭亡的原因")
print(response.content)
print(f"费用：${response.usage['cost_usd']}")
print(f"延迟：{response.latency}秒")

# 多轮对话（带上下文）
session_id = "session_123"
response1 = await orchestrator.chat(
    "分析秦朝灭亡的原因",
    session_id=session_id
)
response2 = await orchestrator.chat(
    "那商鞅变法呢？",  # 自动理解是承接上文
    session_id=session_id
)
```

### 方式 2: REST API

```bash
# 启动服务
uvicorn generic_causal_architecture.api.main:app --reload

# API 文档
# http://localhost:8000/docs
```

```bash
# 发送请求
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{
    "content": "分析秦朝灭亡的原因",
    "domain": "history"
  }'
```

### 方式 3: 命令行工具

```bash
# 交互式对话
causal-chat --config config.yaml

# 单次查询
causal-chat --query "分析秦朝灭亡的原因" --output result.json
```

---

## 配置说明

### 配置文件

```yaml
# config.yaml

# LLM 配置
llm:
  provider: openai  # openai/claude/ollama
  api_key: ${OPENAI_API_KEY}  # 从环境变量读取
  model: gpt-4
  temperature: 0.7
  max_tokens: 2000

# 因果引擎配置
causal:
  confidence_threshold: 0.75
  method: lancet
```

### 环境变量

```bash
# .env 文件
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
OLLAMA_BASE_URL=http://localhost:11434
JWT_SECRET=your-secret-key
VALID_API_KEYS=key1,key2,key3
```

---

## 高级功能

### 1. 自定义意图识别

```python
class CustomOrchestrator(LLMOrchestrator):
    async def _understand_intent(self, user_input, context):
        # 自定义意图识别逻辑
        intent = await super()._understand_intent(user_input, context)
        
        # 添加领域特定逻辑
        if "经济" in user_input:
            intent["domain"] = "economics"
        
        return intent
```

### 2. 自定义数据准备

```python
class CustomOrchestrator(LLMOrchestrator):
    async def _prepare_data(self, intent, domain):
        # 从自定义数据源搜索事件
        events = await self.custom_search(intent["target"])
        return events
    
    async def custom_search(self, query):
        # 实现自定义搜索逻辑
        ...
```

### 3. 自定义结果解释

```python
class CustomOrchestrator(LLMOrchestrator):
    async def _generate_explanation(self, user_input, intent, events, relations, context):
        # 自定义解释风格
        system_prompt = """你是专业的历史学家，用学术语言解释因果关系..."""
        
        # 调用 LLM
        explanation = await self.llm.chat([...])
        return explanation
```

---

## 成本优化

### 1. 使用缓存

```python
from functools import lru_cache

class CachedOrchestrator(LLMOrchestrator):
    @lru_cache(maxsize=1000)
    def _cached_intent(self, user_input_hash):
        # 缓存意图识别结果
        ...
```

### 2. 本地模型优先

```yaml
# 开发环境用本地模型
llm:
  provider: ollama
  model: qwen:7b

# 生产环境用云端模型
# llm:
#   provider: openai
#   model: gpt-4
```

### 3. 批量处理

```python
# 积累一批请求，批量处理
requests = []
for query in queries:
    requests.append(orchestrator.chat(query))

results = await asyncio.gather(*requests)
```

---

## 监控和调试

### 1. 查看用量统计

```python
usage = llm.get_usage()
print(f"总费用：${usage['cost_usd']}")
print(f"Token 数：{usage['total_tokens']}")
print(f"请求数：{usage['request_count']}")
print(f"平均延迟：{usage['avg_latency_sec']}秒")
```

### 2. 查看会话统计

```python
stats = orchestrator.get_session_stats("session_123")
print(stats)
# {
#   "session_id": "session_123",
#   "message_count": 10,
#   "event_count": 50,
#   "relation_count": 25
# }
```

### 3. 清除会话

```python
# 清除单个会话
orchestrator.clear_session("session_123")

# 清除所有会话
orchestrator.clear_all_sessions()
```

---

## 常见问题

### Q: 为什么需要自己配置 LLM？

**A**: 我们的定位是提供因果推断能力，而不是 LLM 服务。让用户自己配置 LLM 有以下优势：
- 用户可以选择自己信任的 LLM 提供商
- 用户可以控制成本
- 用户可以本地部署保护隐私
- 我们可以专注做好因果推断

### Q: 本地模型效果怎么样？

**A**: 本地模型（如 Qwen-7B）对于意图理解、结果解释等任务已经足够好。只有复杂推理才需要云端大模型。

### Q: 费用怎么计算？

**A**: 费用完全由用户自己承担（用自己的 API Key）。我们会实时统计用量，让用户清楚知道花了多少钱。

### Q: 支持哪些 LLM？

**A**: 
- OpenAI: GPT-4, GPT-3.5-Turbo
- Anthropic: Claude-3 系列
- 本地：Ollama 支持的所有模型
- 兼容：任何兼容 OpenAI API 格式的服务

### Q: 如何降低成本？

**A**:
1. 用本地模型（Ollama）- 免费
2. 用便宜的模型（GPT-3.5）- $0.002/次
3. 开启缓存 - 减少重复调用
4. 批量处理 - 降低平均成本

---

## 最佳实践

### 1. 开发环境

```yaml
# 用本地 Ollama（免费）
llm:
  provider: ollama
  model: qwen:7b
```

### 2. 生产环境

```yaml
# 用云端 GPT-4（高质量）
llm:
  provider: openai
  model: gpt-4o
```

### 3. 混合模式

```python
# 简单任务用本地模型
if is_simple_query(query):
    llm = get_ollama_provider()
else:
    llm = get_openai_provider(model="gpt-4")
```

---

## 下一步

- [ ] 实现知识库搜索（自动准备数据）
- [ ] 实现 LLM 降级策略（云端→本地）
- [ ] 添加更多 LLM 提供商支持
- [ ] 优化意图识别准确率
- [ ] 添加 A/B 测试框架

---

## 支持

遇到问题？
- GitHub Issues: https://github.com/your-repo/issues
- 文档：https://docs.generic-causal-arch.com
- 示例：https://github.com/your-repo/examples
