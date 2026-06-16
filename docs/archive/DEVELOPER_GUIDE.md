# 开发者指南 - 开发和测试环境搭建

**最后更新**: 2026-03-27  
**版本**: 2.0.0（生产级）  
**目标读者**: 贡献者、核心开发者

---

## 📋 本指南适合谁

✅ **你想参与项目开发**  
✅ **你想测试完整功能**  
✅ **你想开发示范应用**

---

## 🎯 开发环境 vs 用户环境

### 用户环境（简单）

```bash
pip install generic-causal-architecture
```

用户只需要 Python 包和 PostgreSQL 数据库。

### 开发环境（完整）

```
开发环境包含：
✅ PostgreSQL（生产级数据库）
✅ 开发工具（pytest, black, isort）
✅ FastAPI 服务（API 测试）
✅ 文献整理工具（AI 提示词）
```

**注意**: v2.0.0 不再需要 Redis、Apache AGE，简化了架构。

---

## 🚀 快速搭建开发环境

### Step 1: 克隆代码（1 分钟）

```bash
git clone https://github.com/your-org/generic-causal-architecture.git
cd generic-causal-architecture
```

### Step 2: 安装开发依赖（2 分钟）

```bash
# 安装所有依赖（包括开发工具）
pip install -e ".[dev]"

# 或分步安装
pip install -e .                    # 核心依赖
pip install pytest pytest-cov       # 测试
pip install black isort             # 代码格式化
pip install pre-commit              # Git hooks
pip install psycopg2-binary         # PostgreSQL 驱动
```

### Step 3: 准备数据库（5 分钟）

```bash
# 方式 1：使用 Docker（推荐）
docker run -d \
  --name postgres \
  -e POSTGRES_USER=causal_user \
  -e POSTGRES_PASSWORD=causal_password \
  -e POSTGRES_DB=causal_db \
  -p 5432:5432 \
  postgres:15

# 方式 2：本地安装 PostgreSQL
# Windows: https://www.postgresql.org/download/windows/
# Mac: brew install postgresql
# Linux: sudo apt-get install postgresql

# 创建 schema
psql -U postgres -d causal_db << EOF
CREATE SCHEMA IF NOT EXISTS books;
CREATE SCHEMA IF NOT EXISTS knowledge;
CREATE SCHEMA IF NOT EXISTS causal;
EOF
```

### Step 4: 验证环境（1 分钟）

```bash
# 测试数据库连接
psql -U causal_user -d causal_db -c "SELECT 1;"

# 测试 Python 包
python -c "from generic_causal_architecture.books import BookManager; print('✅ 导入成功')"

# 测试 API 服务（如果开发）
curl http://localhost:8000/health
```

---

## 🏗️ 开发环境架构（v2.0.0）

```
┌─────────────────────────────────────────────────────────┐
│                    你的开发机器                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────┐  ┌──────────────┐                     │
│  │   FastAPI    │  │  文献整理工具  │                     │
│  │   :8000      │  │  (AI 提示词)   │                     │
│  └──────────────┘  └──────────────┘                     │
│         │                  │                             │
│         └──────────────────┼──────────────────┐          │
│                            │                  │          │
│                  ┌─────────┴─────────┐        │          │
│                  │   PostgreSQL      │        │          │
│                  │   :5432           │        │          │
│                  │  ┌─────────────┐  │        │          │
│                  │  │books schema │  │        │          │
│                  │  │knowledge sch│  │        │          │
│                  │  │causal schema│  │        │          │
│                  │  └─────────────┘  │        │          │
│                  └───────────────────┘        │          │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

**简化说明**:
- ✅ 不再需要 Redis（使用 PostgreSQL 连接池）
- ✅ 不再需要 Apache AGE（使用纯 SQL）
- ✅ 不再需要 Grafana/Prometheus（简化监控）

---

## 🔧 开发工具

### 1. 代码格式化

```bash
# 格式化代码
black generic_causal_architecture/
black tests/

# 排序导入
isort generic_causal_architecture/
isort tests/

# 或使用 pre-commit
pre-commit run --all-files
```

### 2. 测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_causal_engine.py

# 查看测试覆盖率
pytest --cov=generic_causal_architecture --cov-report=html

# 打开覆盖率报告
open htmlcov/index.html  # Mac/Linux
start htmlcov\index.html  # Windows
```

### 3. 数据库开发

```bash
# 连接到数据库
psql -U causal_user -d causal_db

# 查看所有 schema
psql> \dn

# 查看 books schema 的表
psql> \dt books.*

# 查询文献
psql> SELECT id, title, author FROM books.books;

# 跨 schema 查询
psql> SELECT b.title, k.name 
      FROM books.books b
      JOIN knowledge.knowledge k ON b.id = k.source_id;

# 导出数据库
pg_dump -U causal_user causal_db > backup.sql

# 导入数据库
psql -U causal_user -d causal_db < backup.sql
```

### 4. API 开发

```bash
# 启动开发服务器
uvicorn generic_causal_architecture.api.main:app --reload --host 0.0.0.0 --port 8000

# 访问 API 文档
# http://localhost:8000/docs

# 访问 ReDoc
# http://localhost:8000/redoc
```

### 5. Web 界面开发

```bash
# 启动 Streamlit
streamlit run web_admin.py --server.port 8501 --server.address 0.0.0.0

# 访问界面
# http://localhost:8501
```

---

## 📦 开发工作流

### 1. 创建功能分支

```bash
git checkout -b feature/your-feature-name
```

### 2. 开发和测试

```bash
# 编写代码
# ...

# 编写测试
# ...

# 运行测试
pytest tests/test_your_feature.py

# 格式化代码
black .
isort .

# 提交
git add .
git commit -m "feat: add your feature"
```

### 3. 创建 Pull Request

```bash
# 推送到远程
git push origin feature/your-feature-name

# 在 GitHub 上创建 Pull Request
# https://github.com/your-org/generic-causal-architecture/pulls
```

### 4. Code Review

```bash
# 等待 Review
# 根据反馈修改代码
# 合并到主分支
```

---

## 🧪 测试指南

### 测试分类

#### 1. 单元测试

```python
# tests/test_causal_engine.py

def test_causal_engine_basic():
    """测试因果引擎基本功能"""
    config = Config()
    engine = CausalEngine(config)
    
    events = [
        EventData(id="e1", name="事件 1", timestamp=1),
        EventData(id="e2", name="事件 2", timestamp=2),
    ]
    
    result = engine.infer_causality(events)
    
    assert len(result.relations) > 0
    assert result.relations[0].confidence > 0
```

#### 2. 集成测试

```python
# tests/test_integration.py

def test_full_workflow():
    """测试完整工作流程"""
    # 1. 初始化存储
    storage = PostgreSQLStorage(config)
    storage.initialize()
    
    # 2. 导入数据
    events = [...]
    storage.add_events(events)
    
    # 3. 因果推断
    engine = CausalEngine(config)
    result = engine.infer_causality(events)
    
    # 4. 验证结果
    assert len(result.relations) > 0
```

#### 3. E2E 测试

```python
# tests/test_e2e.py

def test_api_end_to_end():
    """测试 API 端到端"""
    # 1. 调用 API
    response = client.post("/api/v1/inference", json={
        "events": [...]
    })
    
    # 2. 验证响应
    assert response.status_code == 200
    assert "relations" in response.json()
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定类型测试
pytest -m unit          # 单元测试
pytest -m integration   # 集成测试
pytest -m e2e          # E2E 测试

# 生成覆盖率报告
pytest --cov=generic_causal_architecture --cov-report=html
```

---

## 🐛 调试技巧

### 1. 日志调试

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug("调试信息")
logger.info("一般信息")
logger.warning("警告信息")
```

### 2. 数据库调试

```python
# 打印 SQL
config.storage.echo = True

# 或使用 SQLAlchemy 日志
from sqlalchemy import create_engine
engine = create_engine(url, echo=True)
```

### 3. API 调试

```bash
# 使用 curl 测试
curl -X POST http://localhost:8000/api/v1/inference \
  -H "Content-Type: application/json" \
  -d '{"events": [...]}'

# 或使用 Postman/Insomnia
```

---

## 📚 代码规范

### 命名规范

```python
# 类名：大驼峰
class CausalEngine:
    pass

# 函数名：小写 + 下划线
def infer_causality():
    pass

# 常量：全大写 + 下划线
DEFAULT_CONFIDENCE = 0.7

# 私有方法：单下划线前缀
def _internal_method():
    pass
```

### 文档字符串

```python
def infer_causality(self, events: list[EventData]) -> CausalResult:
    """
    推断事件之间的因果关系
    
    Args:
        events: 事件列表
        
    Returns:
        CausalResult: 包含因果关系的对象
        
    Raises:
        ValueError: 当事件数量不足时
    """
    pass
```

### 类型注解

```python
from typing import Optional, List

def process_events(
    events: List[EventData],
    min_confidence: float = 0.7
) -> Optional[CausalResult]:
    pass
```

---

## 🎯 下一步

### 开发新功能

1. **阅读架构文档** - 了解整体设计
2. **选择功能** - 查看 [ROADMAP.md](ROADMAP.md)
3. **创建分支** - `git checkout -b feature/xxx`
4. **开发和测试** - 遵循本指南
5. **提交 PR** - 等待 Review

### 开发示范应用

1. **参考示例** - 查看 [examples/](../examples/)
2. **选择领域** - 历史、经济、政治等
3. **准备数据** - CSV/JSON/API
4. **实现功能** - 使用本架构
5. **分享成果** - 提交到 examples 目录

---

## 📞 需要帮助？

- 📖 查看 [架构文档](../PROJECT_OVERVIEW.md)
- 💬 参与 [GitHub Discussions](https://github.com/your-org/generic-causal-architecture/discussions)
- 🐛 报告 [Issues](https://github.com/your-org/generic-causal-architecture/issues)
