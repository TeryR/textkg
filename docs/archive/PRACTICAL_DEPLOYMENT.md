# 实用版部署指南

**最后更新**: 2026-03-26  
**版本**: 1.0.0  
**适用场景**: 初期自用、小范围使用、资源有限

---

## 📋 概述

实用版是**简化但功能完整**的部署方案，适合初期自用：

### ✅ **包含的服务**：
- PostgreSQL + Apache AGE（数据库）
- Redis（缓存）
- FastAPI REST API（核心服务）
- Streamlit Web 管理界面

### ❌ **去掉的服务**：
- Prometheus（复杂监控）
- Grafana（可视化 Dashboard）
- Jaeger（链路追踪）
- 负载均衡（单机不需要）

### 💾 **资源需求**：
```
CPU: 2 核（最低）
内存：4 GB（最低）
硬盘：20 GB（最低）
```

---

## 🚀 快速开始（5 分钟）

### 方式 1：自动部署脚本（推荐）

#### Linux/Mac：
```bash
# 1. 运行部署脚本
chmod +x scripts/deploy-practical.sh
./scripts/deploy-practical.sh

# 2. 编辑 .env 文件
nano .env

# 3. 重启服务（修改配置后）
docker-compose -f docker-compose.practical.yml up -d
```

#### Windows：
```powershell
# 1. 运行部署脚本
.\scripts\deploy-practical.ps1

# 2. 编辑 .env 文件（会自动用记事本打开）

# 3. 重启服务（修改配置后）
docker-compose -f docker-compose.practical.yml up -d
```

### 方式 2：手动部署

#### Step 1: 克隆项目
```bash
git clone https://github.com/your-org/generic-causal-architecture.git
cd generic-causal-architecture
```

#### Step 2: 创建配置文件
```bash
# 复制环境变量配置
cp .env.example .env

# 编辑配置（必填 3 项）
# 1. DB_PASSWORD - 数据库密码
# 2. LLM_API_KEY - LLM API Key
# 3. SECRET_KEY - 随机密钥
nano .env
```

#### Step 3: 创建必要目录
```bash
mkdir -p config logs data backups/db
```

#### Step 4: 启动服务
```bash
# 构建并启动
docker-compose -f docker-compose.practical.yml up -d

# 查看状态
docker-compose -f docker-compose.practical.yml ps

# 查看日志
docker-compose -f docker-compose.practical.yml logs -f
```

---

## 🔧 配置说明

### 必填配置（.env 文件）

```bash
# 1. 数据库密码（必须修改！）
DB_PASSWORD=your_secure_password

# 2. LLM API Key（必须配置）
LLM_API_KEY=sk-your_api_key_here
LLM_PROVIDER=openai  # openai, anthropic, ollama

# 3. 随机密钥（必须修改）
SECRET_KEY=generate_random_string
```

### 可选配置

```bash
# 修改端口（如果被占用）
API_PORT=8001  # 默认 8000
WEB_PORT=8502  # 默认 8501
DB_PORT=5433   # 默认 5432

# 调整日志级别
LOG_LEVEL=DEBUG  # DEBUG, INFO, WARNING, ERROR

# 选择 LLM 模型
LLM_MODEL=gpt-4      # OpenAI
LLM_MODEL=claude-3   # Anthropic
LLM_MODEL=llama2     # Ollama（本地）
```

---

## 📊 访问服务

部署完成后，访问以下地址：

| 服务 | 地址 | 说明 |
|------|------|------|
| **API 文档** | http://localhost:8000/docs | Swagger UI |
| **Web 界面** | http://localhost:8501 | 配置管理 |
| **数据库** | localhost:5432 | PostgreSQL |

### 测试 API

```bash
# 健康检查
curl http://localhost:8000/health

# 预期响应
{"status": "healthy", "timestamp": "2026-03-26T10:00:00"}
```

---

## 🛠️ 常用操作

### 服务管理

```bash
# 查看所有服务状态
docker-compose -f docker-compose.practical.yml ps

# 查看日志
docker-compose -f docker-compose.practical.yml logs -f

# 重启某个服务
docker-compose -f docker-compose.practical.yml restart api

# 停止所有服务
docker-compose -f docker-compose.practical.yml down

# 重新启动
docker-compose -f docker-compose.practical.yml up -d
```

### 查看资源使用

```bash
# 实时查看资源使用
docker stats

# 查看容器详情
docker inspect causal-postgres
```

### 数据库操作

```bash
# 进入数据库命令行
docker exec -it causal-postgres psql -U postgres -d causal_db

# 备份数据库
docker exec causal-postgres pg_dump -U postgres causal_db > backup.sql

# 恢复数据库
docker exec -i causal-postgres psql -U postgres causal_db < backup.sql
```

### 导入数据

```bash
# 从 CSV 导入
docker exec causal-api python -m generic_causal_architecture.cli.import \
    --source csv \
    --file /app/data/events.csv \
    --domain history

# 从 JSON 导入
docker exec causal-api python -m generic_causal_architecture.cli.import \
    --source json \
    --file /app/data/events.json
```

---

## 🔍 故障排查

### 问题 1：服务启动失败

**检查日志**：
```bash
docker-compose -f docker-compose.practical.yml logs
```

**常见原因**：
- 端口被占用 → 修改 .env 中的端口
- 内存不足 → 增加服务器内存
- 配置文件错误 → 检查 .env 格式

### 问题 2：API 服务无法访问

**检查服务状态**：
```bash
docker ps | grep causal-api
docker logs causal-api
```

**检查健康状态**：
```bash
curl http://localhost:8000/health
```

### 问题 3：数据库连接失败

**检查数据库状态**：
```bash
docker ps | grep postgres
docker logs causal-postgres
```

**测试连接**：
```bash
docker exec causal-api python -c "
from generic_causal_architecture.config import Config
config = Config.from_file('config/production.yaml')
storage = config.get_storage()
print('数据库连接成功')
"
```

### 问题 4：Web 界面空白

**检查 Web 服务**：
```bash
docker ps | grep causal-web
docker logs causal-web
```

**重启 Web 服务**：
```bash
docker-compose -f docker-compose.practical.yml restart web
```

---

## 📈 资源监控

### 查看 CPU 和内存使用

```bash
# 实时查看
docker stats

# 查看历史（需要安装 docker stats 插件）
docker stats --no-stream
```

### 查看磁盘使用

```bash
# 查看 Docker 磁盘使用
docker system df

# 清理未使用的资源
docker system prune -a
```

### 查看日志大小

```bash
# 查看日志文件大小
du -sh logs/*

# 清空日志
> logs/access.log
> logs/error.log
```

---

## 🔒 安全建议

### 1. 修改默认密码

```bash
# .env 文件
DB_PASSWORD=strong_password_here  # 必须修改！
SECRET_KEY=random_secure_key      # 必须修改！
```

### 2. 限制数据库访问

```yaml
# docker-compose.practical.yml
ports:
  - "127.0.0.1:5432:5432"  # 只允许本地访问
```

### 3. 使用防火墙

```bash
# Linux 防火墙（ufw）
sudo ufw allow 8000/tcp  # API
sudo ufw allow 8501/tcp  # Web
sudo ufw deny 5432/tcp   # 数据库不暴露
```

### 4. 定期备份

```bash
# 创建备份脚本
cat > backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d)
docker exec causal-postgres pg_dump -U postgres causal_db > backups/db/backup_$DATE.sql
# 保留最近 7 天的备份
find backups/db -name "backup_*.sql" -mtime +7 -delete
EOF

chmod +x backup.sh

# 添加到 crontab（每天凌晨 2 点备份）
0 2 * * * /path/to/backup.sh
```

---

## 📊 性能优化

### 1. 调整资源限制

根据服务器配置调整 `docker-compose.practical.yml`：

```yaml
# 如果内存充足（8G+）
api:
  deploy:
    resources:
      limits:
        cpus: '2.0'
        memory: 2G

# 如果内存紧张（4G）
api:
  deploy:
    resources:
      limits:
        cpus: '1.0'
        memory: 1G
```

### 2. 调整 Worker 数量

```yaml
# 4 核以上服务器
command: >
  gunicorn ...
  --workers 4  # 增加 worker

# 2 核服务器
command: >
  gunicorn ...
  --workers 2  # 保持 2 个 worker
```

### 3. 数据库优化

```sql
-- 进入数据库
docker exec -it causal-postgres psql -U postgres -d causal_db

-- 创建索引（提高搜索速度）
CREATE INDEX idx_events_name ON events(name);
CREATE INDEX idx_events_timestamp ON events(timestamp);

-- 定期维护
VACUUM ANALYZE;
```

---

## 🔄 更新部署

### 方式 1：重新构建

```bash
# 拉取最新代码
git pull

# 重新构建镜像
docker-compose -f docker-compose.practical.yml build

# 重启服务
docker-compose -f docker-compose.practical.yml up -d
```

### 方式 2：滚动更新

```bash
# 逐个更新服务
docker-compose -f docker-compose.practical.yml up -d --no-deps api
docker-compose -f docker-compose.practical.yml up -d --no-deps web
```

---

## 📚 相关文档

- [配置管理界面使用指南](CONFIG_UI_GUIDE.md)
- [数据导入指南](DATA_IMPORT_GUIDE.md)
- [搜索功能指南](SEARCH_FEATURE_GUIDE.md)
- [API 文档](http://localhost:8000/docs)

---

## 🎯 下一步

1. **配置 LLM**（通过 Web 界面或 .env）
2. **导入测试数据**（历史事件）
3. **测试因果推断**（API 或 Web 界面）
4. **配置自动备份**（数据安全）

---

## 💡 实用技巧

### 快速查看 API 状态

```bash
# 一键查看
curl -s http://localhost:8000/health | python -m json.tool
```

### 快速重启所有服务

```bash
docker-compose -f docker-compose.practical.yml restart
```

### 快速进入容器调试

```bash
# 进入 API 容器
docker exec -it causal-api bash

# 进入数据库容器
docker exec -it causal-postgres bash
```

### 查看配置是否生效

```bash
# 查看当前配置
docker exec causal-api python -c "
from generic_causal_architecture.config import Config
config = Config.from_file('config/production.yaml')
print('存储类型:', config.storage.storage_type)
print('数据库 URL:', config.storage.database_url)
"
```

---

**最后更新**: 2026-03-26  
**维护者**: Your Name  
**版本**: 1.0.0
