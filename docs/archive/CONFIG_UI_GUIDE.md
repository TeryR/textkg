# 配置管理界面使用指南

**最后更新**: 2026-03-26  
**版本**: 1.0.0

---

## 📋 概述

配置管理界面提供基于 Web 的图形化界面，让非技术人员也能轻松管理系统配置。

**功能特性**：
- ✅ LLM 配置管理（提供商、API Key、模型参数）
- ✅ 数据库配置管理（SQLite、PostgreSQL）
- ✅ 因果引擎参数调整
- ✅ 用量监控 Dashboard
- ✅ 配置导入/导出
- ✅ 配置备份/恢复

---

## 🚀 快速开始

### 安装依赖

```bash
# 安装 Web 界面依赖
pip install "generic-causal-architecture[web]"

# 或直接安装 streamlit
pip install streamlit>=1.30
```

### 启动界面

```bash
# 方式 1：直接运行
streamlit run web_admin.py

# 方式 2：指定端口
streamlit run web_admin.py --server.port 8501

# 方式 3：允许远程访问
streamlit run web_admin.py --server.address 0.0.0.0
```

### 访问界面

打开浏览器访问：
```
http://localhost:8501
```

---

## 📖 功能详解

### 1. Dashboard（主页）

**功能**：
- 系统状态概览
- 快速操作入口
- 当前配置预览

**包含信息**：
- LLM 提供商状态
- 存储类型状态
- 因果引擎状态
- API 服务状态

---

### 2. LLM 配置管理

**配置项**：

| 配置项 | 说明 | 示例 |
|--------|------|------|
| **LLM 提供商** | 选择大模型提供商 | OpenAI / Claude / Ollama |
| **模型名称** | 使用的具体模型 | gpt-4 / claude-3 / llama2 |
| **API Key** | API 认证密钥 | sk-xxx（保存到环境变量） |
| **API Base URL** | API 端点地址 | https://api.openai.com/v1 |
| **Temperature** | 输出随机性 | 0.0-2.0（默认 0.7） |
| **Max Tokens** | 最大输出长度 | 4096（默认） |
| **Ollama Host** | Ollama 服务地址 | http://localhost:11434 |
| **Ollama 模型** | 本地模型名称 | llama2 / mistral |

**使用步骤**：

1. 选择 LLM 提供商
2. 输入模型名称
3. 输入 API Key（敏感信息，自动保存到 `.env` 文件）
4. 配置 API Base URL（可选，使用自定义端点时填写）
5. 调整 Temperature 和 Max Tokens
6. 点击"保存配置"

**配置示例**：

```yaml
llm:
  provider: openai
  model: gpt-4
  api_base: https://api.openai.com/v1
  temperature: 0.7
  max_tokens: 4096
```

**环境变量**（自动保存）：
```bash
LLM_API_KEY=sk-xxxxxxxxxxxxxxxx
```

---

### 3. 数据库配置管理

**支持的存储类型**：

| 类型 | 说明 | 适用场景 |
|------|------|----------|
| **Memory** | 内存存储 | 开发测试、快速验证 |
| **SQLite** | 文件数据库 | 小型项目、单机部署 |
| **PostgreSQL** | 关系型数据库 | 生产环境、多用户 |

#### Memory 存储

**配置**：无需配置，直接使用

#### SQLite 存储

**配置项**：
- 数据库路径（默认：`data/causal.db`）

**示例**：
```yaml
storage:
  storage_type: sqlite
  storage_path: data/causal.db
  pool_size: 10
  echo: false
```

#### PostgreSQL 存储

**配置项**：
- 数据库主机（默认：localhost）
- 端口（默认：5432）
- 数据库名（默认：causal_db）
- 用户名（默认：postgres）
- 密码（保存到环境变量）

**示例**：
```yaml
storage:
  storage_type: postgresql
  database_url: postgresql://user:password@localhost:5432/causal_db
  pool_size: 10
  echo: false
```

**环境变量**（自动保存）：
```bash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=causal_db
DB_USER=postgres
DB_PASSWORD=your_password
```

---

### 4. 因果引擎参数

**配置项**：

| 参数 | 说明 | 默认值 | 范围 |
|------|------|--------|------|
| **启用引擎** | 是否启用因果推断 | ✅ 启用 | - |
| **调试模式** | 输出详细日志 | ❌ 禁用 | - |
| **最小置信度** | 过滤低置信度关系 | 0.7 | 0.0-1.0 |
| **最大推断深度** | 推断链最大深度 | 3 | 1-10 |
| **推断方法** | 使用的推断方法 | seven_step | - |

**推断方法**：
- `seven_step` - 七步验证法（推荐）
- `counterfactual` - 反事实推断
- `bayesian` - 贝叶斯网络
- `granger` - 格兰杰因果

**示例**：
```yaml
causal_engine:
  enabled: true
  debug_mode: false
  min_confidence: 0.7
  max_depth: 3
  method: seven_step
```

---

### 5. 用量监控 Dashboard

**监控指标**：

1. **LLM 调用次数**
   - 总调用次数
   - 按提供商统计
   - 按功能统计

2. **Token 使用量**
   - 总 Token 数
   - 输入 Token
   - 输出 Token

3. **趋势图表**
   - 每日调用趋势
   - Token 使用趋势

**功能按钮**：
- 🔄 **刷新统计** - 更新最新数据
- 🗑️ **重置统计** - 清空统计数据

**示例图表**：
```
用量趋势
├─ 调用次数（7 天）
└─ Token 数（7 天）

按提供商统计
├─ OpenAI: 60%
├─ Claude: 30%
└─ Ollama: 10%

按功能统计
├─ 因果推断：50%
├─ 意图理解：30%
└─ 结果解释：20%
```

---

### 6. 配置管理

#### 查看当前配置

**功能**：以 YAML 格式显示当前完整配置

**操作**：
- 复制配置内容
- 用于审计和调试

#### 导入配置

**步骤**：
1. 点击"上传 YAML 配置文件"
2. 选择 `.yaml` 或 `.yml` 文件
3. 预览配置内容
4. 点击"应用配置"

**支持格式**：
```yaml
llm:
  provider: openai
  model: gpt-4
storage:
  storage_type: sqlite
  storage_path: data/causal.db
```

#### 导出配置

**功能**：下载当前配置为 YAML 文件

**用途**：
- 备份配置
- 迁移到其他环境
- 版本控制

**文件名格式**：
```
config_YYYYMMDD_HHMMSS.yaml
```

#### 备份管理

**自动备份**：
- 每次修改配置时自动创建备份
- 备份文件：`config/production.backup.YYYYMMDD_HHMMSS.yaml`

**手动恢复**：
1. 在备份列表中选择备份文件
2. 点击"恢复"按钮
3. 确认后配置恢复

**备份保留**：
- 默认显示最近 5 个备份
- 手动删除旧备份文件

---

## 🔐 安全建议

### API Key 保护

**✅ 正确做法**：
- 使用配置界面保存 API Key（自动存入 `.env`）
- 不要将 `.env` 提交到版本控制
- 定期更换 API Key

**❌ 错误做法**：
- 硬编码在代码中
- 提交到 Git 仓库
- 在公开场合分享

### 数据库密码

**保护措施**：
- 密码保存到环境变量
- 配置文件只保存连接字符串（不含密码）
- 使用强密码策略

### 访问控制

**生产环境建议**：
1. 启用 Streamlit 密码保护
2. 配置防火墙规则
3. 使用 HTTPS
4. 限制访问 IP

**创建 `.streamlit/secrets.toml`**：
```toml
[general]
password = "your_secure_password"
```

---

## 🛠️ 高级用法

### 自定义主题

**创建 `.streamlit/config.toml`**：
```toml
[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"
```

### 多环境配置

**开发环境**：
```bash
streamlit run web_admin.py --server.port 8501
```

**生产环境**：
```bash
streamlit run web_admin.py \
  --server.port 80 \
  --server.address 0.0.0.0 \
  --server.headless true
```

### 集成到现有应用

**作为子应用运行**：
```python
# 在主应用中嵌入
import subprocess

subprocess.run([
    "streamlit", "run", "web_admin.py",
    "--server.port", "8501"
])
```

---

## ⚠️ 常见问题

### 问题 1：无法启动界面

**错误**：
```
ModuleNotFoundError: No module named 'streamlit'
```

**解决**：
```bash
pip install streamlit>=1.30
```

### 问题 2：端口被占用

**错误**：
```
Address already in use
```

**解决**：
```bash
# 使用其他端口
streamlit run web_admin.py --server.port 8502

# 或查找并关闭占用端口的进程
netstat -ano | findstr :8501
taskkill /PID <PID> /F
```

### 问题 3：配置不生效

**原因**：配置需要重启应用才能生效

**解决**：
1. 保存配置后，重启相关服务
2. 检查配置文件是否正确保存
3. 查看日志确认配置加载

### 问题 4：API Key 保存失败

**原因**：`.env` 文件权限问题

**解决**：
```bash
# 检查文件权限
ls -la .env

# 修改权限（Linux/Mac）
chmod 644 .env

# Windows：右键 → 属性 → 安全 → 编辑
```

### 问题 5：中文乱码

**原因**：文件编码问题

**解决**：
- 确保配置文件使用 UTF-8 编码
- Streamlit 会自动处理 UTF-8
- 检查终端编码设置

---

## 📊 配置示例

### 示例 1：开发环境配置

```yaml
# LLM 配置
llm:
  provider: openai
  model: gpt-3.5-turbo
  api_base: https://api.openai.com/v1
  temperature: 0.7
  max_tokens: 2048

# 存储配置
storage:
  storage_type: sqlite
  storage_path: data/dev.db
  pool_size: 5
  echo: true

# 引擎配置
causal_engine:
  enabled: true
  debug_mode: true
  min_confidence: 0.5
  max_depth: 2
  method: seven_step
```

### 示例 2：生产环境配置

```yaml
# LLM 配置
llm:
  provider: openai
  model: gpt-4
  api_base: https://api.openai.com/v1
  temperature: 0.5
  max_tokens: 4096

# 存储配置
storage:
  storage_type: postgresql
  database_url: postgresql://user:***@db.example.com:5432/causal_prod
  pool_size: 20
  echo: false

# 引擎配置
causal_engine:
  enabled: true
  debug_mode: false
  min_confidence: 0.8
  max_depth: 3
  method: seven_step
```

### 示例 3：本地模型配置

```yaml
# LLM 配置（使用 Ollama）
llm:
  provider: ollama
  model: llama2
  ollama_host: http://localhost:11434
  ollama_model: llama2
  temperature: 0.7
  max_tokens: 4096

# 存储配置
storage:
  storage_type: sqlite
  storage_path: data/local.db

# 引擎配置
causal_engine:
  enabled: true
  debug_mode: false
  min_confidence: 0.7
  max_depth: 3
```

---

## 🎯 最佳实践

### 1. 配置管理

- ✅ 使用版本控制管理配置文件
- ✅ 敏感信息使用环境变量
- ✅ 定期备份配置
- ✅ 区分开发/生产环境

### 2. 安全加固

- ✅ 使用强密码
- ✅ 定期更换 API Key
- ✅ 限制访问 IP
- ✅ 启用 HTTPS

### 3. 性能优化

- ✅ 生产环境使用 PostgreSQL
- ✅ 配置合适的连接池大小
- ✅ 启用缓存（Redis）
- ✅ 监控资源使用

### 4. 监控告警

- ✅ 配置用量告警
- ✅ 监控 API 调用失败率
- ✅ 记录异常日志
- ✅ 定期检查备份

---

## 📚 相关文档

- [配置指南](CONFIG_GUIDE.md) - 配置文件详解
- [数据导入指南](DATA_IMPORT_GUIDE.md) - 数据导入工具
- [部署指南](DEPLOYMENT_GUIDE.md) - 生产环境部署

---

## 🎮 快速参考

### 常用命令

```bash
# 启动界面
streamlit run web_admin.py

# 指定端口
streamlit run web_admin.py --server.port 8501

# 允许远程访问
streamlit run web_admin.py --server.address 0.0.0.0

# 静默模式
streamlit run web_admin.py --server.headless true
```

### 文件位置

| 文件 | 路径 | 说明 |
|------|------|------|
| 主程序 | `web_admin.py` | Streamlit 应用 |
| 配置文件 | `config/production.yaml` | 主配置 |
| 环境变量 | `.env` | 敏感信息 |
| 备份文件 | `config/production.backup.*.yaml` | 配置备份 |

### 端口说明

| 服务 | 默认端口 | 说明 |
|------|----------|------|
| Streamlit | 8501 | Web 界面 |
| FastAPI | 8000 | REST API |
| PostgreSQL | 5432 | 数据库 |
| Ollama | 11434 | 本地模型 |

---

**最后更新**: 2026-03-26  
**维护者**: Your Name  
**版本**: 1.0.0
