# PostgreSQL+AGE 部署指南

## 快速开始 (5 分钟部署)

### 方式 1: Docker Compose (推荐)

#### 1. 启动所有服务

```bash
cd sources/generic-causal-architecture
docker-compose up -d
```

#### 2. 查看日志

```bash
docker-compose logs -f
```

#### 3. 验证部署

```bash
# 进入数据库容器
docker exec -it causal-postgres psql -U postgres -d causal_db

# 测试 AGE 扩展
psql> LOAD 'age';
psql> SET search_path = ag_catalog, "$user", public;
psql> SELECT create_graph('test_graph');
```

#### 4. 停止服务

```bash
docker-compose down
```

#### 5. 清除所有数据 (谨慎使用)

```bash
docker-compose down -v
```

---

### 方式 2: 手动部署 PostgreSQL+AGE

#### 1. 安装 PostgreSQL 15+

```bash
# Ubuntu/Debian
sudo apt-get install -y postgresql-15 postgresql-server-dev-15

# macOS (Homebrew)
brew install postgresql@15
```

#### 2. 安装 Apache AGE

```bash
# 从源码编译
git clone https://github.com/apache/age.git
cd age
make
sudo make install
```

#### 3. 配置数据库

```bash
# 创建数据库
createdb causal_db

# 启用 AGE 扩展
psql -d causal_db -c "LOAD 'age';"
psql -d causal_db -c "SET search_path = ag_catalog, \"$user\", public;"
psql -d causal_db -c "SELECT create_graph('causal_graph');"
```

#### 4. 设置环境变量

```bash
export DATABASE_URL="postgresql://postgres:causal_password@localhost:5432/causal_db"
```

---

## 使用示例

### Python 代码使用

```python
from generic_causal_architecture.storage import PostgreSQLStorage
from generic_causal_architecture.storage.storage_interface import EventData, CausalRelation

# 1. 创建存储实例
storage = PostgreSQLStorage(
    database_url="postgresql://postgres:causal_password@localhost:5432/causal_db",
    pool_size=10,
    echo=True  # 打印 SQL（调试用）
)

# 2. 初始化
storage.initialize()

# 3. 添加事件
event = EventData(
    id="event_1",
    name="武昌起义",
    timestamp={'year': 1911, 'month': 10, 'day': 10},
    location="武汉",
    event_type="POLITICAL",
    description="辛亥革命的开端"
)
storage.add_event(event)

# 4. 添加因果关系
relation = CausalRelation(
    source_id="event_1",
    target_id="event_2",
    relation_type="causes",
    confidence=0.95,
    evidence=["历史文献 1", "历史文献 2"]
)
storage.add_causal_relation(relation)

# 5. 查询事件
event = storage.get_event("event_1")
print(f"事件：{event.name}")

# 6. 图查询 (Cypher)
path = storage.get_causal_path("event_1", "event_2")
print(f"因果路径：{path}")
```

---

## 性能优化

### 1. 连接池配置

```python
# 推荐配置
storage = PostgreSQLStorage(
    pool_size=10,  # 生产环境建议 10-20
    echo=False     # 生产环境关闭 SQL 日志
)
```

### 2. 批量插入

```python
# 批量添加事件 (事务)
events = [EventData(id=f"event_{i}", name=f"事件{i}", timestamp={'year': 2024}) 
          for i in range(100)]

conn = storage._get_connection()
try:
    cursor = conn.cursor()
    for event in events:
        cursor.execute("""
            INSERT INTO events (id, name, timestamp_json)
            VALUES (%s, %s, %s)
            ON CONFLICT (id) DO NOTHING
        """, (event.id, event.name, json.dumps(event.timestamp)))
    conn.commit()
finally:
    storage._release_connection(conn)
```

### 3. 索引优化

PostgreSQL 存储已经创建了以下索引:
- `idx_events_type`: 事件类型索引
- `idx_events_timestamp`: 时间戳 GIN 索引 (支持 JSONB)
- `idx_relations_type`: 关系类型索引

如需添加自定义索引:

```python
storage._execute_sql("""
    CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_events_location 
    ON events(location)
""")
```

---

## 监控和维护

### 1. 查看数据库大小

```sql
SELECT pg_size_pretty(pg_database_size('causal_db'));
```

### 2. 查看表大小

```sql
SELECT 
    relname AS table_name,
    pg_size_pretty(pg_total_relation_size(relid)) AS total_size
FROM pg_catalog.pg_statio_user_tables
ORDER BY pg_total_relation_size(relid) DESC;
```

### 3. 清理旧数据

```python
# 删除指定时间之前的事件
storage._execute_sql("""
    DELETE FROM events 
    WHERE timestamp_json->>'year' < '1900'
""", fetch=False)
```

### 4. 备份数据库

```bash
# 备份
pg_dump -U postgres causal_db > backup_$(date +%Y%m%d).sql

# 恢复
psql -U postgres causal_db < backup_20240101.sql
```

---

## 故障排查

### 问题 1: 无法连接数据库

```bash
# 检查容器状态
docker-compose ps

# 查看数据库日志
docker-compose logs postgres

# 测试连接
psql -h localhost -U postgres -d causal_db
```

### 问题 2: AGE 扩展不可用

```sql
-- 检查 AGE 是否安装
SELECT * FROM pg_extension WHERE extname = 'age';

-- 手动加载
LOAD 'age';
SET search_path = ag_catalog, "$user", public;
```

### 问题 3: 连接池耗尽

```python
# 增加连接池大小
storage = PostgreSQLStorage(pool_size=20)

# 检查连接泄漏
print(f"活跃连接数：{storage._pool.used()}")
```

---

## 生产环境建议

### 1. 安全性

- ✅ 修改默认密码
- ✅ 限制数据库访问 IP
- ✅ 使用 SSL 连接
- ✅ 定期备份

### 2. 性能

- ✅ 使用连接池 (10-20)
- ✅ 配置合适的 shared_buffers (内存的 25%)
- ✅ 定期 VACUUM 和 ANALYZE
- ✅ 监控慢查询

### 3. 高可用

- ✅ 主从复制
- ✅ 自动故障转移
- ✅ 定期演练

### 4. 监控

推荐监控指标:
- 连接数
- QPS/TPS
- 慢查询数量
- 磁盘使用率
- 内存使用率

---

## 下一步

部署完成后，可以:

1. 运行集成测试验证功能
   ```bash
   python tests/test_integration_suite.py
   ```

2. 运行性能基准测试
   ```bash
   python tests/test_performance.py
   ```

3. 开始开发应用
   ```python
   from generic_causal_architecture.core import CausalEngine
   from generic_causal_architecture.storage import PostgreSQLStorage
   
   storage = PostgreSQLStorage()
   storage.initialize()
   engine = CausalEngine(storage)
   ```
