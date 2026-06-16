# 生产环境部署指南

**版本**: 1.0  
**最后更新**: 2026-03-26  
**适用环境**: Linux (Ubuntu 20.04+)

---

## 前置要求

### 系统要求

- **操作系统**: Ubuntu 20.04+ / CentOS 7+
- **内存**: 最少 4GB，推荐 8GB+
- **CPU**: 最少 2 核，推荐 4 核+
- **磁盘**: 最少 20GB，推荐 100GB+ SSD

### 依赖服务

- **PostgreSQL**: 14+ (带 Apache AGE 扩展)
- **Redis**: 6+ (可选，用于缓存)
- **Python**: 3.10+

---

## 1. 环境准备

### 1.1 安装系统依赖

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y python3.10 python3.10-venv python3-pip
sudo apt install -y postgresql postgresql-contrib redis-server

# CentOS/RHEL
sudo yum install -y python3.10 python3-devel
sudo yum install -y postgresql-server postgresql-contrib redis
```

### 1.2 创建应用用户

```bash
sudo useradd -m -s /bin/bash causal-app
sudo su - causal-app
```

---

## 2. 数据库配置

### 2.1 安装 Apache AGE

```bash
# 克隆 AGE 仓库
git clone https://github.com/apache/age.git
cd age

# 编译安装
make PG_CONFIG=/usr/bin/pg_config
sudo make install
```

### 2.2 创建数据库

```bash
# 切换到 postgres 用户
sudo su - postgres

# 创建数据库
psql -c "CREATE DATABASE causal_db ENCODING 'UTF8';"
psql -c "CREATE USER causal_app WITH PASSWORD '强密码';"
psql -c "GRANT ALL PRIVILEGES ON DATABASE causal_db TO causal_app;"

# 加载 AGE 扩展
psql -d causal_db -c "LOAD 'age';"
psql -d causal_db -c "SELECT create_graph('causal_graph');"
```

### 2.3 配置 pg_hba.conf

```bash
# 编辑 PostgreSQL 配置
sudo vim /etc/postgresql/14/main/pg_hba.conf

# 添加本地连接规则
local   causal_db   causal_app   md5
host    causal_db   causal_app   127.0.0.1/32   md5
```

---

## 3. 应用部署

### 3.1 克隆代码

```bash
cd /opt
sudo git clone https://github.com/your-org/generic-causal-architecture.git
sudo chown -R causal-app:causal-app generic-causal-architecture
cd generic-causal-architecture
```

### 3.2 创建虚拟环境

```bash
python3.10 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -e ".[all]"  # 安装所有可选依赖
```

### 3.3 配置环境变量

```bash
# 创建环境配置文件
cat > .env << EOF
# 数据库配置
DATABASE_URL=postgresql://causal_app:强密码@localhost:5432/causal_db

# Redis 配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# LLM 配置
LLM_API_KEY=your_api_key
LLM_PROVIDER=openai

# 其他配置
PYTHONUNBUFFERED=1
EOF

# 设置权限
chmod 600 .env
```

### 3.4 配置生产环境

```bash
# 复制生产配置文件
cp config/production.yaml config/app.yaml

# 编辑配置（根据需要调整）
vim config/app.yaml
```

---

## 4. 系统服务配置

### 4.1 创建 systemd 服务

```bash
sudo vim /etc/systemd/system/causal-architecture.service
```

**服务文件内容**:

```ini
[Unit]
Description=Generic Causal Architecture
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=causal-app
Group=causal-app
WorkingDirectory=/opt/generic-causal-architecture
Environment="PATH=/opt/generic-causal-architecture/venv/bin"
EnvironmentFile=/opt/generic-causal-architecture/.env
ExecStart=/opt/generic-causal-architecture/venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always
RestartSec=10

# 安全设置
NoNewPrivileges=true
PrivateTmp=true

# 日志
StandardOutput=journal
StandardError=journal
SyslogIdentifier=causal-architecture

[Install]
WantedBy=multi-user.target
```

### 4.2 启动服务

```bash
# 重新加载 systemd
sudo systemctl daemon-reload

# 启用服务
sudo systemctl enable causal-architecture

# 启动服务
sudo systemctl start causal-architecture

# 查看状态
sudo systemctl status causal-architecture
```

---

## 5. 日志配置

### 5.1 配置日志轮转

```bash
sudo vim /etc/logrotate.d/causal-architecture
```

**logrotate 配置**:

```
/var/log/causal-architecture/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 0640 causal-app causal-app
    sharedscripts
    postrotate
        systemctl reload causal-architecture > /dev/null 2>&1 || true
    endscript
}
```

### 5.2 查看日志

```bash
# 实时查看日志
sudo journalctl -u causal-architecture -f

# 查看应用日志文件
tail -f /var/log/causal-architecture/app.log
```

---

## 6. 监控配置

### 6.1 健康检查端点

应用提供以下健康检查端点：

- `GET /health` - 基本健康检查
- `GET /health/db` - 数据库连接检查
- `GET /health/redis` - Redis 连接检查

### 6.2 Prometheus 指标

应用暴露 Prometheus 指标在 `http://localhost:9090/metrics`

**关键指标**:
- `causal_events_total` - 事件总数
- `causal_relations_total` - 关系总数
- `causal_inference_duration_seconds` - 推断耗时
- `causal_db_connections_active` - 活跃连接数

### 6.3 配置告警

```yaml
# Prometheus alerting rules
groups:
  - name: causal-architecture
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
        for: 5m
        annotations:
          summary: "高错误率告警"
          
      - alert: DatabaseConnectionPoolExhausted
        expr: causal_db_connections_active > 18
        for: 2m
        annotations:
          summary: "数据库连接池即将耗尽"
```

---

## 7. 备份策略

### 7.1 数据库备份

```bash
# 创建备份脚本
cat > /opt/backup-causal-db.sh << 'EOF'
#!/bin/bash
set -e

BACKUP_DIR="/backup/causal-db"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/causal_db_$DATE.sql.gz"

mkdir -p $BACKUP_DIR

# 备份数据库
pg_dump -U causal_app causal_db | gzip > $BACKUP_FILE

# 删除 7 天前的备份
find $BACKUP_DIR -name "*.sql.gz" -mtime +7 -delete

echo "Backup completed: $BACKUP_FILE"
EOF

chmod +x /opt/backup-causal-db.sh
```

### 7.2 配置定时任务

```bash
# 编辑 crontab
crontab -e

# 每天凌晨 2 点备份
0 2 * * * /opt/backup-causal-db.sh >> /var/log/causal-backup.log 2>&1
```

---

## 8. 安全加固

### 8.1 防火墙配置

```bash
# 只开放必要端口
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

### 8.2 SSL/TLS 配置

```bash
# 使用 Let's Encrypt 配置 HTTPS
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

### 8.3 数据库加密

```sql
-- 启用 SSL 连接
ALTER SYSTEM SET ssl = on;
ALTER SYSTEM SET ssl_cert_file = '/etc/ssl/certs/server.crt';
ALTER SYSTEM SET ssl_key_file = '/etc/ssl/private/server.key';
```

---

## 9. 性能优化

### 9.1 PostgreSQL 优化

```conf
# /etc/postgresql/14/main/postgresql.conf
shared_buffers = 2GB              # 系统内存的 25%
effective_cache_size = 6GB        # 系统内存的 75%
work_mem = 64MB
maintenance_work_mem = 512MB
max_connections = 100
```

### 9.2 应用优化

```yaml
# config/production.yaml
performance:
  batch_size: 100
  async_enabled: true
  worker_count: 4
  query_timeout: 30
```

---

## 10. 故障排查

### 10.1 常见问题

**问题 1**: 数据库连接失败

```bash
# 检查 PostgreSQL 状态
sudo systemctl status postgresql

# 检查连接
psql -U causal_app -d causal_db -h localhost
```

**问题 2**: 应用启动失败

```bash
# 查看日志
sudo journalctl -u causal-architecture -n 100

# 检查依赖
source venv/bin/activate
pip check
```

### 10.2 性能诊断

```bash
# 查看慢查询
psql -d causal_db -c "SELECT * FROM pg_stat_statements ORDER BY mean_exec_time DESC LIMIT 10;"

# 查看连接数
psql -d causal_db -c "SELECT count(*) FROM pg_stat_activity;"
```

---

## 11. 升级流程

### 11.1 应用升级

```bash
# 停止服务
sudo systemctl stop causal-architecture

# 备份当前版本
cd /opt
sudo cp -r generic-causal-architecture generic-causal-architecture.backup

# 拉取新代码
cd generic-causal-architecture
git pull

# 更新依赖
source venv/bin/activate
pip install -e ".[all]"

# 运行迁移（如果有）
python scripts/migrate.py

# 重启服务
sudo systemctl start causal-architecture
```

### 11.2 回滚

```bash
# 停止服务
sudo systemctl stop causal-architecture

# 恢复备份
cd /opt
sudo rm -rf generic-causal-architecture
sudo mv generic-causal-architecture.backup generic-causal-architecture

# 重启服务
sudo systemctl start causal-architecture
```

---

## 12. 检查清单

部署完成后，请确认以下项目：

- [ ] 数据库连接正常
- [ ] 应用健康检查通过
- [ ] 日志正常输出
- [ ] 监控指标正常
- [ ] 备份任务正常运行
- [ ] SSL 证书有效
- [ ] 防火墙配置正确
- [ ] 性能指标符合预期

---

## 联系支持

- **文档**: https://generic-causal-architecture.readthedocs.io
- **Issues**: https://github.com/your-org/generic-causal-architecture/issues
- **邮件**: support@yourdomain.com
