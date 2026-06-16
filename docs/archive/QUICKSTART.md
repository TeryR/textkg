# 快速开始 - Generic Causal Architecture

欢迎使用通用因果架构！本指南将帮助你在 5 分钟内开始使用。

---

## 📋 目录

- [安装](#安装)
- [快速开始](#快速开始)
- [使用示例](#使用示例)
- [Docker 部署](#docker-部署)
- [下一步](#下一步)

---

## 安装

### 方式 1：从源码安装（推荐）

```bash
# 克隆项目
git clone https://github.com/your-org/generic-causal-architecture.git
cd generic-causal-architecture

# 安装依赖
pip install -e .
```

### 方式 2：使用 pip

```bash
pip install generic-causal-architecture
```

### 方式 3：Docker（零安装）

```bash
# 使用 docker-compose
docker-compose up -d
```

---

## 快速开始

### 1. 配置存储

编辑 `config/default.yaml`：

```yaml
storage:
  storage_type: postgresql  # 或 memory / sqlite
  database_url: postgresql://postgres:causal_password@localhost:5432/causal_db
  pool_size: 5
  echo: false
```

### 2. 启动 PostgreSQL（如果使用 PostgreSQL 存储）

```bash
# 使用 Docker
docker run --name causal-postgres \
  -e POSTGRES_PASSWORD=causal_password \
  -p 5432:5432 \
  -d apache/age:latest
```

### 3. 开始使用

```python
from generic_causal_architecture.config import Config
from generic_causal_architecture.storage import EventData, CausalRelation

# 加载配置
config = Config.from_yaml("config/default.yaml")

# 获取存储
storage = config.get_storage()
storage.initialize()

# 添加事件
event1 = EventData(
    id="wuchang_uprising",
    name="武昌起义",
    timestamp={"year": 1911, "month": 10, "day": 10},
    location="武昌",
    event_type="革命"
)

event2 = EventData(
    id="qing_dynasty_end",
    name="清朝结束",
    timestamp={"year": 1912, "month": 2, "day": 12},
    location="北京",
    event_type="政权更迭"
)

storage.add_event(event1)
storage.add_event(event2)

# 添加因果关系
relation = CausalRelation(
    source_id="wuchang_uprising",
    target_id="qing_dynasty_end",
    relation_type="direct_cause",
    confidence=0.95
)

storage.add_causal_relation(relation)

# 查询因果路径
path = storage.get_causal_path("wuchang_uprising", "qing_dynasty_end")
print(f"因果路径：{' -> '.join(path)}")

# 输出：因果路径：wuchang_uprising -> qing_dynasty_end
```

---

## 使用示例

### 示例 1：从配置加载

```python
from generic_causal_architecture.config import Config

config = Config.from_yaml("config/default.yaml")
storage = config.get_storage()
storage.initialize()
```

### 示例 2：直接创建存储

```python
from generic_causal_architecture.storage import PostgreSQLStorage

storage = PostgreSQLStorage(
    database_url="postgresql://postgres:causal_password@localhost:5432/causal_db",
    pool_size=5,
    echo=False
)
storage.initialize()
```

### 示例 3：使用因果引擎

```python
from generic_causal_architecture.core import CausalEngine

# 创建因果引擎
engine = CausalEngine(storage)

# 获取所有事件
events = storage.get_all_events()

# 因果推断
causal_network = engine.infer_causality(events)

# 获取因果网络
print(f"事件数：{len(events)}")
print(f"关系数：{len(causal_network)}")
```

### 示例 4：高级查询

```python
# 查询因果路径
path = storage.get_causal_path("event_a", "event_b", max_length=10)

# 查询影响链（下游）
forward_chain = storage.get_influence_chain("event_a", direction='forward')

# 查询影响链（上游）
backward_chain = storage.get_influence_chain("event_b", direction='backward')

# 按类型查询事件
events = storage.query_events_by_type("革命")

# 按时间范围查询
events = storage.query_events_by_time(
    start_time={"year": 1900},
    end_time={"year": 1920}
)
```

---

## Docker 部署

### 使用 docker-compose（推荐）

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 进入应用容器
docker-compose run --rm app bash

# 停止服务
docker-compose down
```

### 手动部署

```bash
# 1. 启动 PostgreSQL
docker run --name causal-postgres \
  -e POSTGRES_PASSWORD=causal_password \
  -p 5432:5432 \
  -d apache/age:latest

# 2. 构建应用镜像
docker build -t causal-arch .

# 3. 运行应用
docker run --rm \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/data:/app/data \
  --link causal-postgres:postgres \
  causal-arch \
  python examples/quick_start.py
```

---

## 下一步

### 📚 学习更多

- [架构文档](docs/ARCHITECTURE.md) - 了解整体架构
- [存储指南](docs/STORAGE_GUIDE.md) - 存储系统详解
- [API 文档](docs/API.md) - 完整 API 参考

### 🔧 高级功能

- [领域适配器](docs/DOMAIN_ADAPTERS.md) - 扩展到新领域
- [集成指南](docs/INTEGRATION.md) - 集成外部工具
- [方法论](docs/METHODOLOGY.md) - 因果推断方法论

### 🎯 示例项目

- [历史分析示例](examples/history_example.py)
- [PostgreSQL 示例](examples/postgresql_example.py)
- [快速开始示例](examples/quick_start.py)

---

## 🆘 常见问题

### Q: PostgreSQL 连接失败？

**A**: 确保 PostgreSQL 容器正在运行：

```bash
docker ps | grep causal-postgres
```

如果未运行，启动它：

```bash
docker start causal-postgres
```

### Q: 如何切换存储类型？

**A**: 修改 `config/default.yaml`：

```yaml
storage:
  storage_type: memory  # 或 sqlite 或 postgresql
```

### Q: 如何查看日志？

**A**: 启用调试模式：

```yaml
debug: true
log_level: DEBUG
```

---

## 📞 获取帮助

- **GitHub Issues**: [提交问题](https://github.com/your-org/generic-causal-architecture/issues)
- **文档**: [完整文档](https://generic-causal-architecture.readthedocs.io)
- **示例**: [示例代码](examples/)

---

**祝你使用愉快！** 🎉
