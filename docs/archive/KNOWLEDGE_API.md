# 知识模块 API 文档

**版本**: 2.0.0  
**最后更新**: 2026-03-27  
**状态**: 生产就绪

---

## 📚 目录

1. [快速开始](#快速开始)
2. [核心 API](#核心-api)
3. [使用示例](#使用示例)
4. [最佳实践](#最佳实践)
5. [常见问题](#常见问题)

---

## 🚀 快速开始

### 安装

```bash
pip install generic-causal-architecture
```

### 5 分钟入门

```python
from generic_causal_architecture.knowledge import (
    KnowledgeUnit,
    KnowledgeType,
    BuiltInKnowledgeBase,
    KnowledgeExtractor,
    KnowledgeUpdater,
)
from generic_causal_architecture.storage import MemoryStorage, Config
from generic_causal_architecture.llm import LLMProvider

# 1. 使用内置知识库
built_in = BuiltInKnowledgeBase()
print(f"内置知识数量：{len(built_in)}")

# 2. 创建自定义知识
knowledge = KnowledgeUnit(
    name="商鞅变法",
    content="公元前 356 年，商鞅在秦国推行变法...",
    knowledge_type=KnowledgeType.EVENT,
    confidence=0.95
)

# 3. 存储和管理知识
storage = MemoryStorage()
storage.initialize()
storage.add_knowledge(knowledge)

# 4. 查询知识
stored = storage.get_knowledge(knowledge.id)
print(f"存储的知识：{stored.name}")
```

---

## 🔧 核心 API

### 1. KnowledgeUnit - 知识单元

**所有知识类型的基类**

#### 构造函数

```python
KnowledgeUnit(
    id: str = None,              # 唯一标识符（自动生成）
    name: str = "",              # 知识名称
    content: str = "",           # 知识内容
    knowledge_type: KnowledgeType = KnowledgeType.EVENT,  # 知识类型
    confidence: float = 0.5,     # 置信度（0.0-1.0）
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED,  # 验证状态
    evidence: List[Evidence] = [],       # 证据列表
    sources: List[Source] = [],          # 来源列表
    relations: List[Relation] = [],      # 关系列表
    metadata: Dict[str, Any] = {},       # 元数据
)
```

#### 核心方法

```python
# 添加证据
knowledge.add_evidence(evidence: Evidence)

# 移除证据
knowledge.remove_evidence(evidence_id: str)

# 添加关系
knowledge.add_relation(relation: Relation)

# 更新版本
knowledge.update_version(modified_by: str, change_log: str)

# 序列化
data = knowledge.to_dict()

# 反序列化
knowledge = KnowledgeUnit.from_dict(data)
```

#### 使用示例

```python
from generic_causal_architecture.knowledge import (
    KnowledgeUnit, KnowledgeType, Evidence, VerificationStatus
)

# 创建事件
event = KnowledgeUnit(
    name="商鞅变法",
    content="公元前 356 年，商鞅在秦国推行变法，内容包括...",
    knowledge_type=KnowledgeType.EVENT,
    confidence=0.95,
    verification_status=VerificationStatus.VERIFIED
)

# 添加证据
event.add_evidence(Evidence(
    content="《史记·商君列传》记载...",
    type="literature",
    strength=0.9,
    confidence=0.95,
    supports=True
))

# 添加关系
from generic_causal_architecture.knowledge import Relation

relation = Relation(
    type="causes",
    target_id="event_qin_unification",
    description="商鞅变法为秦统一六国奠定基础"
)
event.add_relation(relation)
```

---

### 2. BuiltInKnowledgeBase - 内置知识库

**开箱即用的基础知识**

#### 构造函数

```python
BuiltInKnowledgeBase()
```

#### 核心方法

```python
# 获取所有知识
all_knowledge = built_in.get_all()

# 按类型获取
patterns = built_in.get_causal_patterns()  # 因果规律
methods = built_in.get_methodologies()     # 方法论
concepts = built_in.get_concepts()         # 概念

# 按 ID 获取
knowledge = built_in.get_by_id("cp_reform_strength_unity")

# 搜索
results = built_in.search("改革")

# 统计
count = len(built_in)
```

#### 包含内容

- **15 个基础因果规律**：改革强国、腐败衰退、科技发展等
- **5 个基础方法论**：因果论七步检验法、柳叶刀方法等
- **10 个基础事件类型**：政治事件、经济事件等
- **15 个基础概念**：因果关系、置信度等

#### 使用示例

```python
from generic_causal_architecture.knowledge import BuiltInKnowledgeBase, KnowledgeType

built_in = BuiltInKnowledgeBase()

# 获取所有因果规律
patterns = built_in.get_causal_patterns()
for pattern in patterns:
    print(f"{pattern.name}: {pattern.content[:50]}...")

# 获取特定知识
reform_pattern = built_in.get_by_id("cp_reform_strength_unity")
print(f"改革强国论置信度：{reform_pattern.confidence}")

# 搜索相关知识
results = built_in.search("统一")
for result in results:
    print(f"- {result.name} (置信度：{result.confidence})")
```

---

### 3. KnowledgeExtractor - 知识提取器

**从文本中完整提取知识**

#### 构造函数

```python
KnowledgeExtractor(
    llm: LLMProvider,     # LLM 提供者
    config: Config = None # 配置对象（可选）
)
```

#### 核心方法

```python
# 从单个文本提取
result = await extractor.extract_from_text(
    text: str,
    extract_types: List[KnowledgeType] = None,  # None=提取所有类型
    include_relations: bool = True,
    validate: bool = True
)

# 批量提取
results = await extractor.extract_batch(
    texts: List[str],
    progress_callback: callable = None
)

# 获取统计
stats = extractor.get_statistics()
```

#### 使用示例

```python
from generic_causal_architecture.knowledge import KnowledgeExtractor
from generic_causal_architecture.llm import LLMProvider
from generic_causal_architecture.config import Config

# 初始化
config = Config()
llm = LLMProvider(config)
extractor = KnowledgeExtractor(llm, config)

# 提取知识
text = """
商鞅变法后，秦国国力大增，最终在公元前 221 年统一六国。
这一历史进程体现了改革强国的历史规律。
"""

result = await extractor.extract_from_text(text)

# 查看结果
print(f"提取了 {len(result.knowledge_set.items)} 个知识")
print(f"平均置信度：{result.confidence:.2f}")
print(f"LLM 调用次数：{result.llm_calls}")

for knowledge in result.knowledge_set.items:
    print(f"\n{knowledge.name} ({knowledge.knowledge_type.value})")
    print(f"  内容：{knowledge.content[:100]}...")
    print(f"  置信度：{knowledge.confidence}")
```

---

### 4. KnowledgeUpdater - 知识自更新

**管理知识的添加、修改、删除**

#### 构造函数

```python
KnowledgeUpdater(
    storage: StorageInterface,  # 存储接口
    auto_commit: bool = True,   # 是否自动提交
    enable_audit: bool = True   # 是否启用审计日志
)
```

#### 核心方法

```python
# 添加知识
result = await updater.add(
    knowledge: KnowledgeUnit,
    operated_by: str = None,
    reason: str = ""
)

# 修改知识
result = await updater.modify(
    knowledge_id: str,
    changes: Dict[str, Any],
    operated_by: str = None,
    reason: str = ""
)

# 删除知识
result = await updater.delete(
    knowledge_id: str,
    operated_by: str = None,
    reason: str = ""
)

# 回滚
result = await updater.rollback(
    knowledge_id: str,
    target_version: str,
    operated_by: str = None,
    reason: str = ""
)

# 批量更新
results = await updater.batch_update(
    knowledge_set: KnowledgeSet,
    operated_by: str = None,
    reason: str = ""
)

# 获取审计日志
logs = updater.get_audit_logs(
    knowledge_id: str = None,
    operation: str = None,
    limit: int = 100
)
```

#### 使用示例

```python
from generic_causal_architecture.knowledge import KnowledgeUpdater, KnowledgeUnit
from generic_causal_architecture.storage import MemoryStorage

# 初始化
storage = MemoryStorage()
storage.initialize()
updater = KnowledgeUpdater(storage, auto_commit=True, enable_audit=True)

# 添加知识
knowledge = KnowledgeUnit(
    name="新知识",
    content="这是新添加的知识内容",
    knowledge_type=KnowledgeType.EVENT
)

result = await updater.add(knowledge, operated_by="user123", reason="添加新知识")
if result.success:
    print(f"添加成功，ID: {result.knowledge_id}")

# 修改知识
result = await updater.modify(
    knowledge.knowledge_id,
    {"content": "更新后的内容", "confidence": 0.9},
    operated_by="user123",
    reason="更新内容和置信度"
)

# 查看审计日志
logs = updater.get_audit_logs(limit=10)
for log in logs:
    print(f"{log.operation}: {log.knowledge_name} by {log.operated_by}")
```

---

## 📖 使用示例

### 示例 1：完整工作流

```python
"""
完整工作流示例：从内置知识库到自定义知识管理
"""

from generic_causal_architecture.knowledge import (
    KnowledgeUnit, KnowledgeType, BuiltInKnowledgeBase,
    KnowledgeExtractor, KnowledgeUpdater, Evidence
)
from generic_causal_architecture.storage import MemoryStorage, Config
from generic_causal_architecture.llm import LLMProvider

async def main():
    # 1. 初始化
    config = Config()
    storage = MemoryStorage()
    storage.initialize()
    llm = LLMProvider(config)
    
    # 2. 加载内置知识库
    built_in = BuiltInKnowledgeBase()
    print(f"加载了 {len(built_in)} 个内置知识")
    
    # 3. 将内置知识添加到存储
    updater = KnowledgeUpdater(storage)
    await updater.batch_update(
        built_in.get_all(),
        operated_by="system",
        reason="初始化内置知识库"
    )
    
    # 4. 从文本提取新知识
    extractor = KnowledgeExtractor(llm, config)
    
    text = """
    王安石变法是北宋时期的一次重要改革，包括青苗法、募役法等新法。
    虽然短期内增加了财政收入，但由于触动既得利益，最终失败。
    """
    
    result = await extractor.extract_from_text(text)
    print(f"提取了 {len(result.knowledge_set.items)} 个知识")
    
    # 5. 添加到存储
    for knowledge in result.knowledge_set.items:
        await updater.add(knowledge, operated_by="user123")
    
    # 6. 查询和搜索
    results = storage.search_knowledge("改革")
    print(f"\n搜索'改革'找到 {len(results)} 个结果:")
    for k in results[:5]:
        print(f"  - {k.name} (置信度：{k.confidence})")
    
    # 7. 统计分析
    stats = storage.get_knowledge_statistics()
    print(f"\n知识统计:")
    print(f"  总数：{stats['total_count']}")
    print(f"  按类型：{stats['by_type']}")
    print(f"  平均置信度：{stats['avg_confidence']}")

# 运行
import asyncio
asyncio.run(main())
```

### 示例 2：批量处理

```python
"""
批量处理示例：从多个文献中提取知识
"""

from generic_causal_architecture.knowledge import KnowledgeExtractor, KnowledgeSet
from generic_causal_architecture.storage import MemoryStorage

async def batch_extract():
    # 准备文献
    texts = [
        "商鞅变法使秦国由弱变强...",
        "王安石变法虽然失败，但影响深远...",
        "明治维新使日本快速现代化...",
    ]
    
    # 初始化
    storage = MemoryStorage()
    storage.initialize()
    extractor = KnowledgeExtractor(llm, config)
    
    # 批量提取
    def progress(current, total):
        print(f"进度：{current}/{total} ({current/total*100:.1f}%)")
    
    results = await extractor.extract_batch(
        texts,
        progress_callback=progress
    )
    
    # 汇总结果
    all_knowledge = KnowledgeSet(name="批量提取结果")
    for result in results:
        all_knowledge.items.extend(result.knowledge_set.items)
    
    print(f"总共提取了 {len(all_knowledge.items)} 个知识")
    
    # 保存到存储
    updater = KnowledgeUpdater(storage)
    await updater.batch_update(all_knowledge, operated_by="batch_processor")

asyncio.run(batch_extract())
```

### 示例 3：知识验证和修正

```python
"""
知识验证和修正示例
"""

from generic_causal_architecture.knowledge import KnowledgeUpdater, KnowledgeUnit
from generic_causal_architecture.storage import MemoryStorage

async def validate_and_fix():
    storage = MemoryStorage()
    storage.initialize()
    updater = KnowledgeUpdater(storage)
    
    # 添加知识
    knowledge = KnowledgeUnit(
        name="测试知识",
        content="原始内容",
        confidence=0.5  # 初始置信度较低
    )
    await updater.add(knowledge)
    
    # 添加证据提升置信度
    from generic_causal_architecture.knowledge import Evidence
    
    knowledge.add_evidence(Evidence(
        content="证据 1：文献记载...",
        strength=0.8,
        confidence=0.9,
        supports=True
    ))
    knowledge.add_evidence(Evidence(
        content="证据 2：考古发现...",
        strength=0.7,
        confidence=0.85,
        supports=True
    ))
    
    # 更新知识
    await updater.modify(
        knowledge.id,
        {
            "content": "更新后的内容（基于证据）",
            "confidence": 0.85,  # 置信度提升
        },
        operated_by="validator",
        reason="添加证据并更新置信度"
    )
    
    # 查看审计历史
    logs = updater.get_audit_logs(knowledge_id=knowledge.id)
    print(f"知识 '{knowledge.name}' 的变更历史:")
    for log in logs:
        print(f"  {log.operated_at}: {log.operation} - {log.reason}")

asyncio.run(validate_and_fix())
```

---

## 🎯 最佳实践

### 1. 知识建模

```python
# ✅ 好的做法：详细的内容描述
knowledge = KnowledgeUnit(
    name="商鞅变法",
    content="""
    公元前 356 年，商鞅在秦孝公支持下推行变法。
    主要内容包括：废井田、开阡陌、实行郡县制、奖励耕战等。
    变法使秦国由弱变强，为后来统一六国奠定基础。
    """,
    knowledge_type=KnowledgeType.EVENT,
    confidence=0.95,
    verification_status=VerificationStatus.VERIFIED
)

# ❌ 不好的做法：内容过于简略
knowledge = KnowledgeUnit(
    name="商鞅变法",
    content="秦国的一次改革",
    confidence=0.5
)
```

### 2. 证据管理

```python
# ✅ 好的做法：添加多个高质量证据
knowledge.add_evidence(Evidence(
    content="《史记·商君列传》：'商君者，卫之诸庶孽公子也...'",
    type="literature",
    strength=0.9,
    confidence=0.95,
    supports=True,
    source=Source(
        title="史记",
        author="司马迁",
        year=-94
    )
))

# 添加多个证据
knowledge.add_evidence(Evidence(
    content="《战国策》记载...",
    type="literature",
    strength=0.85,
    confidence=0.90,
    supports=True
))
```

### 3. 版本控制

```python
# ✅ 好的做法：详细的变更日志
await updater.modify(
    knowledge_id,
    {"confidence": 0.9},
    operated_by="user123",
    reason="添加新证据（考古发现），置信度从 0.75 提升到 0.9"
)

# ❌ 不好的做法：模糊的变更日志
await updater.modify(
    knowledge_id,
    {"confidence": 0.9},
    reason="更新"
)
```

### 4. 批量操作

```python
# ✅ 好的做法：带进度回调
def progress(current, total):
    print(f"处理中：{current}/{total} ({current/total*100:.1f}%)")

results = await extractor.extract_batch(
    texts,
    progress_callback=progress
)

# ❌ 不好的做法：没有进度追踪
results = await extractor.extract_batch(texts)
```

---

## ❓ 常见问题

### Q1: 如何选择知识类型？

**A**: 根据知识的性质选择：

- **Event**: 具体发生的事件（如"商鞅变法"）
- **Theory**: 理论、学说（如"改革强国论"）
- **Method**: 方法论、方法（如"因果论七步检验法"）
- **Concept**: 概念、术语（如"因果关系"）
- **Pattern**: 模式、规律（如"腐败→衰退→灭亡"）
- **Rule**: 规则、经验法则（如"乱世用重典"）

### Q2: 置信度如何设置？

**A**: 置信度基于证据：

- **0.0-0.3**: 低置信度（证据不足或有反证）
- **0.3-0.6**: 中等置信度（有一些证据）
- **0.6-0.8**: 高置信度（充分证据）
- **0.8-1.0**: 很高置信度（充分证据 + 交叉验证）

### Q3: 如何处理知识冲突？

**A**: 使用 `VerificationStatus`:

- **UNVERIFIED**: 未验证（新添加）
- **PARTIAL**: 部分验证（有支撑但不充分）
- **VERIFIED**: 已验证（充分验证）
- **CONTESTED**: 有争议（存在矛盾证据）
- **REFUTED**: 已证伪（有充分反证）

### Q4: 内置知识库可以修改吗？

**A**: 可以，但不建议直接修改。建议：

1. 复制内置知识到自定义存储
2. 在自定义存储中修改
3. 保留内置知识库作为参考

### Q5: 如何备份和恢复知识？

**A**: 使用存储的 save/load 方法：

```python
# 备份
storage.save("backup.pkl")

# 恢复
storage.load("backup.pkl")
```

---

## 📚 相关文档

- [项目总览](../PROJECT_OVERVIEW.md)
- [开发路线图](docs/ROADMAP.md)
- [架构优化](ARCHITECTURE_OPTIMIZATION.md)
- [用户指南](USER_GUIDE.md)
- [开发者指南](DEVELOPER_GUIDE.md)

---

**最后更新**: 2026-03-27  
**维护者**: Generic Causal Architecture Team
