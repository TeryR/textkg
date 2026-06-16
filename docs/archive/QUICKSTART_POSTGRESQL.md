# PostgreSQL+AGE 快速开始指南

## 5 分钟快速上手

### 步骤 1: 启动数据库

```bash
cd sources/generic-causal-architecture

# Windows PowerShell
.\scripts\deploy.ps1

# Linux/Mac
./scripts/deploy.sh
```

### 步骤 2: 运行示例

```bash
# 使用 Docker
docker-compose run --rm app python examples/postgresql_quickstart.py

# 或直接运行 (需要本地 Python 环境)
python examples/postgresql_quickstart.py
```

### 步骤 3: 验证结果

如果看到以下输出，说明部署成功:

```
================================================================================
PostgreSQL 存储快速开始示例
================================================================================

[1/6] 连接数据库...
✓ 存储实例创建完成

[2/6] 初始化数据库...
✓ 数据库初始化完成 (表、索引、图)

[3/6] 添加事件...
✓ 添加事件：武昌起义
✓ 添加事件：中华民国成立
✓ 添加事件：清朝结束

[4/6] 添加因果关系...
✓ 添加关系：武昌起义 → 中华民国成立 (置信度：0.95)
✓ 添加关系：武昌起义 → 清朝结束 (置信度：0.90)

[5/6] 查询数据...
✓ 查询事件：武昌起义
  - 时间：{'year': 1911, 'month': 10, 'day': 10}
  - 地点：武汉，中国
  - 参与者：孙武，蒋翊武，黄兴
✓ 查询关系：武昌起义 → 中华民国成立
  - 置信度：0.95
  - 证据：历史文献 1, 历史文献 2
✓ 数据库统计:
  - 事件总数：3
  - 关系总数：2

[6/6] 图查询 (Apache AGE)...
✓ 查询所有事件节点：3 个
✓ 查询因果路径：2 条
✓ 查询因果关系模式：2 个

================================================================================
示例完成！
================================================================================
```

---

## 下一步

### 运行集成测试

```bash
docker-compose run --rm app python tests/test_integration_suite.py
```

### 运行性能测试

```bash
docker-compose run --rm app python tests/test_postgresql_performance.py
```

### 开始开发

```python
from generic_causal_architecture.storage import PostgreSQLStorage
from generic_causal_architecture.storage.storage_interface import EventData, CausalRelation

# 创建存储
storage = PostgreSQLStorage(
    database_url="postgresql://postgres:causal_password@localhost:5432/causal_db"
)
storage.initialize()

# 添加事件
event = EventData(
    id="my_event",
    name="我的事件",
    timestamp={'year': 2024},
    event_type="POLITICAL"
)
storage.add_event(event)

# 使用因果引擎
from generic_causal_architecture.core import CausalEngine
engine = CausalEngine(storage)
```

---

## 常见问题

### Q1: 无法连接数据库

**解决方案**:
```bash
# 检查容器状态
docker-compose ps

# 查看数据库日志
docker-compose logs postgres

# 重启数据库
docker-compose restart postgres
```

### Q2: AGE 扩展不可用

**解决方案**:
```bash
# 进入数据库容器
docker exec -it causal-postgres bash

# 测试 AGE
psql -U postgres -d causal_db -c "LOAD 'age';"
```

### Q3: 权限问题 (Linux/Mac)

**解决方案**:
```bash
chmod +x scripts/deploy.sh
./scripts/deploy.sh
```

---

## 资源

- 📖 完整部署文档：[DEPLOYMENT.md](DEPLOYMENT.md)
- 🧪 性能测试：[test_postgresql_performance.py](tests/test_postgresql_performance.py)
- 💡 使用示例：[postgresql_quickstart.py](examples/postgresql_quickstart.py)
- 🐳 Docker 配置：[docker-compose.yml](docker-compose.yml)

---

## 清理

### 停止服务

```bash
docker-compose down
```

### 删除所有数据 (谨慎使用)

```bash
docker-compose down -v
```
