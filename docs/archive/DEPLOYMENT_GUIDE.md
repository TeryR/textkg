# Docker 部署指南

**最后更新**: 2026-03-26  
**版本**: 1.0.0

---

## 📋 概述

本文档详细介绍如何使用 Docker 和 Docker Compose 部署 Generic Causal Architecture 生产环境。

**部署架构**：
```
┌─────────────────────────────────────────────────────────────────┐
│                        用户访问                                  │
└─────────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│  API 服务     │    │  Web 界面    │    │  Grafana     │
│  :8000        │    │  :8501       │    │  :3000       │
└───────────────┘    └───────────────┘    └───────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                              ▼
                    ┌───────────────────┐
                    │  Frontend Network │
                    └───────────────────┘
                              │
                              ▼
                    ┌───────────────────┐
                    │   Backend Network │ (内部网络)
                    └───────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│  PostgreSQL   │    │    Redis      │    │  Prometheus  │
│  :5432        │    │    :6379      │    │   :9090      │
└───────────────┘    └───────────────┘    └───────────────┘
```

---

## 🚀 快速开始

### 前置要求

| 要求 | 说明 | 安装 |
|------|------|------|
| **Docker** | 容器引擎 | [Docker Desktop](https://www.docker.com/products/docker-desktop) |
| **Docker Compose** | 容器编排 | Docker Desktop 已包含 |
| **4GB+ 内存** | 运行所有服务 | - |
| **20GB+ 磁盘** | 镜像和数据 | - |

### 一键部署

#### Linux/macOS

```bash
# 克隆项目
git clone https://github.com/your-org/generic-causal-architecture.git
cd generic-causal-architecture

# 运行部署脚本
chmod +x scripts/deploy.sh
./scripts/deploy.sh
```

#### Windows

```powershell
# 克隆项目
git clone https://github.com/your-org/generic-causal-architecture.git
cd generic-causal-architecture

# 运行部署脚本
.\scripts\deploy.ps1
```

### 首次配置

首次运行会创建 `.env` 配置文件，需要修改以下内容：

```bash
# 编辑环境变量
nano .env

# 必须修改的配置
LLM_API_KEY=your_api_key_here      # 替换为你的 API Key
DB_PASSWORD=change_this_password    # 修改数据库密码
SECRET_KEY=generate_random_key      # 修改为随机密钥
GRAFANA_ADMIN_PASSWORD=your_password  # 修改 Grafana 密码
```

### 验证部署

部署完成后，访问：

| 服务 | 地址 | 说明 |
|------|------|------|
| **API 服务** | http://localhost:8000 | REST API |
| **API 文档** | http://localhost:8000/docs | Swagger 文档 |
| **Web 界面** | http://localhost:8501 | 配置管理 |
| **Prometheus** | http://localhost:9090 | 监控 |
| **Grafana** | http://localhost:3000 | Dashboard |

---

## 🛠️ 手动部署

### 1. 克隆项目

```bash
git clone https://github.com/your-org/generic-causal-architecture.git
cd generic-causal-architecture
```

### 2. 创建配置文件

#### .env 文件

```bash
# 复制示例配置
cp .env.example .env

# 编辑配置
nano .env
```

**必需配置**：
```bash
# LLM API Key（必需）
LLM_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx

# 数据库密码（必需）
DB_PASSWORD=your_secure_password

# 安全密钥（必需）
SECRET_KEY=generate_a_random_secure_key

# Grafana 密码（必需）
GRAFANA_ADMIN_PASSWORD=your_grafana_password
```

#### production.yaml

```bash
# 复制示例配置
cp config/production.yaml.example config/production.yaml
```

### 3. 构建镜像

```bash
# 构建应用镜像
docker build -t generic-causal-architecture:latest .
```

### 4. 启动服务

```bash
# 启动所有服务（后台运行）
docker-compose -f docker-compose.prod.yml up -d

# 或使用 docker compose（新版）
docker compose -f docker-compose.prod.yml up -d
```

### 5. 验证服务

```bash
# 查看服务状态
docker-compose -f docker-compose.prod.yml ps

# 查看日志
docker-compose -f docker-compose.prod.yml logs -f

# 检查健康状态
curl http://localhost:8000/health
```

---

## 📖 详细配置

### 环境变量

| 变量 | 默认值 | 说明 | 必需 |
|------|--------|------|------|
| `DB_PASSWORD` | - | PostgreSQL 密码 | ✅ |
| `DB_NAME` | causal_db | 数据库名 | - |
| `DB_USER` | postgres | 数据库用户 | - |
| `DB_PORT` | 5432 | 数据库端口 | - |
| `LLM_API_KEY` | - | LLM API Key | ✅ |
| `LLM_PROVIDER` | openai | LLM 提供商 | - |
| `LLM_MODEL` | gpt-4 | LLM 模型 | - |
| `API_PORT` | 8000 | API 服务端口 | - |
| `WEB_PORT` | 8501 | Web 界面端口 | - |
| `SECRET_KEY` | - | 应用密钥 | ✅ |
| `LOG_LEVEL` | INFO | 日志级别 | - |

### 端口配置

| 端口 | 服务 | 说明 |
|------|------|------|
| 5432 | PostgreSQL | 数据库（可选暴露） |
| 6379 | Redis | 缓存（内部使用） |
| 8000 | FastAPI | REST API |
| 8501 | Streamlit | Web 界面 |
| 9090 | Prometheus | 监控 |
| 3000 | Grafana | Dashboard |

### 资源限制

每个服务都配置了资源限制，生产环境可根据服务器配置调整：

```yaml
# docker-compose.prod.yml 中的资源限制示例
deploy:
  resources:
    limits:
      cpus: '2.0'      # 最多使用 2 CPU
      memory: 2G       # 最多使用 2GB 内存
    reservations:
      cpus: '0.5'      # 最低保留 0.5 CPU
      memory: 512M     # 最低保留 512MB 内存
```

---

## 🔧 常用操作

### 服务管理

```bash
# 启动所有服务
docker-compose -f docker-compose.prod.yml up -d

# 停止所有服务
docker-compose -f docker-compose.prod.yml down

# 重启指定服务
docker-compose -f docker-compose.prod.yml restart api

# 查看服务日志
docker-compose -f docker-compose.prod.yml logs -f api

# 查看实时状态
docker-compose -f docker-compose.prod.yml ps
```

### 数据库操作

```bash
# 备份数据库
docker exec causal-postgres pg_dump -U postgres causal_db > backup.sql

# 恢复数据库
docker exec -i causal-postgres psql -U postgres causal_db < backup.sql

# 连接数据库
docker exec -it causal-postgres psql -U postgres -d causal_db
```

### 镜像管理

```bash
# 重新构建镜像
docker build -t generic-causal-architecture:latest .

# 清理未使用的镜像
docker image prune -f

# 查看镜像大小
docker images generic-causal-architecture
```

### 日志管理

```bash
# 查看所有日志
docker-compose -f docker-compose.prod.yml logs

# 查看最近 100 行
docker-compose -f docker-compose.prod.yml logs --tail=100

# 实时跟踪日志
docker-compose -f docker-compose.prod.yml logs -f

# 查看特定服务日志
docker-compose -f docker-compose.prod.yml logs -f api
```

---

## 🔐 安全配置

### 生产环境建议

1. **修改默认密码**
   ```bash
   # .env 文件中修改
   DB_PASSWORD=your_strong_password
   GRAFANA_ADMIN_PASSWORD=your_grafana_password
   SECRET_KEY=$(openssl rand -hex 32)
   ```

2. **限制端口访问**
   ```yaml
   # docker-compose.prod.yml 中
   ports:
     - "127.0.0.1:8000:8000"  # 只允许本地访问
   ```

3. **启用 HTTPS**
   使用 Nginx 或 Traefik 反向代理，配置 SSL 证书

4. **定期更新镜像**
   ```bash
   # 定期拉取最新镜像
   docker pull generic-causal-architecture:latest
   ```

### 网络安全

生产环境网络配置：

```yaml
networks:
  frontend-network:
    driver: bridge
  backend-network:
    driver: bridge
    internal: true  # 内部网络，不访问外部
```

---

## 🔍 监控配置

### Prometheus

已配置自动采集以下指标：

- API 请求次数
- 响应时间
- 错误率
- 内存使用
- CPU 使用

### Grafana Dashboard

访问 http://localhost:3000，使用以下凭据登录：
- 用户名：`admin`
- 密码：`.env 中的 GRAFANA_ADMIN_PASSWORD`

**预置 Dashboard**：
- API 性能监控
- 资源使用监控
- LLM 调用统计

---

## ⚠️ 故障排查

### 问题 1：服务启动失败

**检查日志**：
```bash
docker-compose -f docker-compose.prod.yml logs
```

**常见原因**：
- 端口被占用 → 修改端口配置
- 内存不足 → 增加 Docker 内存限制
- 配置文件错误 → 检查 .env 和 production.yaml

### 问题 2：数据库连接失败

**检查数据库状态**：
```bash
docker ps | grep postgres
docker logs causal-postgres
```

**检查连接**：
```bash
docker exec causal-api ping postgres
docker exec causal-api python -c "from sqlalchemy import create_engine; engine = create_engine('${DATABASE_URL}'); engine.connect()"
```

### 问题 3：API 服务无响应

**检查健康状态**：
```bash
curl http://localhost:8000/health
```

**检查进程**：
```bash
docker exec causal-api ps aux
docker logs causal-api
```

### 问题 4：Web 界面无法访问

**检查服务状态**：
```bash
docker ps | grep web
docker logs causal-web
```

**检查端口**：
```bash
netstat -an | grep 8501
```

---

## 📊 性能优化

### 1. 调整资源限制

根据服务器配置调整 `docker-compose.prod.yml` 中的资源限制。

### 2. 启用缓存

确保 Redis 服务正常运行：
```bash
docker-compose -f docker-compose.prod.yml up -d redis
```

### 3. 数据库优化

- 调整连接池大小
- 启用查询缓存
- 定期 VACUUM

### 4. API 性能

- 使用 Gunicorn 多进程
- 启用响应压缩
- 配置合适的超时时间

---

## 🔄 更新部署

### 方法 1：重新构建

```bash
# 拉取最新代码
git pull

# 重新构建镜像
docker build -t generic-causal-architecture:latest .

# 重启服务
docker-compose -f docker-compose.prod.yml up -d
```

### 方法 2：滚动更新

```bash
# 逐个更新服务
docker-compose -f docker-compose.prod.yml up -d --no-deps api
docker-compose -f docker-compose.prod.yml up -d --no-deps web
```

### 方法 3：使用 Watchtower（推荐）

```bash
# 启动 Watchtower
docker run -d \
  --name watchtower \
  -v /var/run/docker.sock:/var/run/docker.sock \
  containrrr/watchtower \
  --interval 3600 \
  generic-causal-architecture
```

---

## 📝 备份和恢复

### 1. 配置文件备份

```bash
# 备份配置
tar -czf config_backup_$(date +%Y%m%d).tar.gz config/ .env
```

### 2. 数据库备份

```bash
# 备份数据库
docker exec causal-postgres pg_dump -U postgres causal_db > db_backup_$(date +%Y%m%d).sql

# 恢复数据库
docker exec -i causal-postgres psql -U postgres causal_db < db_backup_20260326.sql
```

### 3. 完整备份

```bash
# 备份所有数据
docker-compose -f docker-compose.prod.yml down
tar -czf backup_$(date +%Y%m%d).tar.gz data/ config/ .env backups/
```

---

## 📚 相关文档

- [配置管理界面使用指南](CONFIG_UI_GUIDE.md)
- [数据导入工具使用指南](DATA_IMPORT_GUIDE.md)
- [搜索功能指南](SEARCH_FEATURE_GUIDE.md)
- [API 文档](http://localhost:8000/docs)

---

## 🎯 下一步

1. 配置 LLM API Key（如果尚未配置）
2. 导入测试数据
3. 测试因果推断功能
4. 配置监控告警

---

**最后更新**: 2026-03-26  
**维护者**: Your Name  
**版本**: 1.0.0
