# 知识提取与因果推理使用指南

## 概述

本系统实现了从古籍文献中提取因果知识，并构建 AGE 图数据库支持因果推理的完整流程。

## 架构

```
古籍文献 → 知识提取 → 知识存储 → AGE图同步 → 因果推理查询
    ↓           ↓           ↓           ↓            ↓
  14,770    Knowledge   PostgreSQL   Apache      链式查询
  章节      Unit        关系库       AGE图       多跳推理
```

## 已实现的组件

### 1. 知识提取脚本 (`scripts/extract_knowledge.py`)

**功能**：
- 从 PostgreSQL 读取古籍章节
- 调用 LLM（Gemini/gpt-4o 等）提取因果知识
- 自动去重（增量提取）
- 存入知识表并同步到 AGE 图

**使用方式**：

```bash
# 提取指定书籍
python scripts/extract_knowledge.py --book "孙子兵法"

# 提取指定分类
python scripts/extract_knowledge.py --category "子藏/兵家"

# 提取所有未处理的书籍
python scripts/extract_knowledge.py --all

# 指定模型和批次大小
python scripts/extract_knowledge.py --book "论语" --model gpt-4o --batch-size 5

# 只显示将要处理的章节（不实际提取）
python scripts/extract_knowledge.py --book "史记" --dry-run

# 强制重新提取（忽略增量记录）
python scripts/extract_knowledge.py --book "史记" --force
```

**配置要求**：
- 环境变量 `LLM_API_KEY` 或 `config/default.yaml` 中的 `llm.api_key`
- PostgreSQL 数据库运行（Docker）

### 2. 因果推理查询工具 (`scripts/query_causal.py`)

**功能**：
- 因果链查询：查找 A → B 之间的所有因果路径
- 多跳推理：从某个事件出发，沿因果链向前/向后探索
- 邻居查询：查看某个知识的直接关联
- 知识搜索：全文搜索知识库
- 图谱统计：查看整个知识图谱的状态

**使用方式**：

```bash
# 因果链查询
python scripts/query_causal.py chain --from "商鞅变法" --to "秦统一"

# 多跳推理（向前找结果）
python scripts/query_causal.py hop --from "商鞅变法" --depth 3 --direction outgoing

# 多跳推理（向后找原因）
python scripts/query_causal.py hop --from "秦统一" --depth 3 --direction incoming

# 邻居查询
python scripts/query_causal.py neighbors --name "商鞅变法"

# 知识搜索
python scripts/query_causal.py search --query "变法"

# 图谱统计
python scripts/query_causal.py stats
```

### 3. AGE 图同步 (`storage/postgresql_storage.py`)

**自动同步**：
- 知识添加时自动创建 AGE 节点
- 关系添加时自动创建 AGE 边
- 支持的知识类型：EVENT, THEORY, METHOD, CONCEPT, RULE, PATTERN, ARGUMENT, CAUSAL_RELATION
- 支持的关系类型：CAUSES, SUPPORTS, CONFLICTS, RELATED, INHERITS

**图查询方法**：
- `query_causal_chain_via_graph()` - 因果链查询
- `query_neighbors_via_graph()` - 邻居查询
- `query_multi_hop_reasoning()` - 多跳推理
- `get_graph_stats()` - 图统计

### 4. 知识模型 (`knowledge/models.py`)

**KnowledgeUnit**：
```python
- id: 唯一标识
- name: 知识名称
- content: 详细内容
- knowledge_type: 知识类型（枚举）
- confidence: 置信度（0-1）
- verification_status: 验证状态
- evidence: 证据列表
- sources: 来源列表
- relations: 关系列表
- metadata: 元数据
```

**知识类型**：
- `EVENT` - 历史事件
- `THEORY` - 理论观点
- `METHOD` - 方法论
- `CONCEPT` - 核心概念
- `RULE` - 规律法则
- `PATTERN` - 因果模式
- `ARGUMENT` - 论证
- `CAUSAL_RELATION` - 因果关系

## 数据库状态

当前数据库包含：
- **古籍**：166 本
- **章节**：14,770 个
- **知识**：4 个（商鞅变法、秦统一六国、改革强国论、变法→国强→统一）
- **关系**：4 个因果关系

## 完整工作流程

### 1. 启动数据库

```bash
docker start causal-postgres
```

### 2. 提取知识

```bash
# 从《孙子兵法》提取知识
python scripts/extract_knowledge.py --book "孙子兵法" --batch-size 5
```

### 3. 查询因果链

```bash
# 查询从变法到统一的因果链
python scripts/query_causal.py chain --from "商鞅变法" --to "秦统一六国"
```

### 4. 查看统计

```bash
python scripts/query_causal.py stats
```

## 生产级特性

### 错误处理
- 所有数据库操作有 try-except 包裹
- LLM 调用失败优雅降级
- JSON 解析失败返回空列表
- 详细的日志记录

### 增量提取
- 记录已提取的章节 ID
- 避免重复提取
- 支持 `--force` 强制重新提取

### 配置管理
- 支持环境变量
- 支持 YAML 配置文件
- 命令行参数覆盖

### 类型安全
- 完整的类型注解
- 枚举类型定义
- 数据验证

## 扩展计划

1. **批量提取优化**：并发处理多个章节
2. **知识去重**：基于语义相似度去重
3. **可视化**：生成知识图谱可视化
4. **推理引擎**：集成 CausalEngine 进行复杂推理
5. **API 服务**：提供 REST API

## 注意事项

1. LLM API 有费用，大批量提取前请确认预算
2. 提取质量依赖 LLM 能力，建议用 GPT-4 或 Gemini
3. AGE 图查询语法有限制，复杂查询需要适配
4. 定期备份数据库

## 故障排除

### 数据库连接失败
```bash
# 检查 Docker 容器
docker ps | grep causal-postgres

# 重启容器
docker restart causal-postgres
```

### LLM API 错误
```bash
# 检查 API Key
echo $LLM_API_KEY

# 测试连接
python -c "import os; print('Key exists:', bool(os.getenv('LLM_API_KEY')))"
```

### 知识提取为空
- 检查书籍名称是否正确（模糊匹配）
- 使用 `--dry-run` 查看可提取的章节
- 检查 LLM 响应格式
