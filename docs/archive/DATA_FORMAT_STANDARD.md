# 数据格式标准文档

**版本**: 1.0  
**最后更新**: 2026-03-27  
**用途**: 为文本处理人员提供标准数据格式规范

---

## 📋 目录

1. [核心数据类型](#1-核心数据类型)
2. [事件数据格式](#2-事件数据格式)
3. [因果关系数据格式](#3-因果关系数据格式)
4. [知识单元数据格式](#4-知识单元数据格式)
5. [辅助数据结构](#5-辅助数据结构)
6. [完整示例](#6-完整示例)
7. [数据提交指南](#7-数据提交指南)

---

## 1. 核心数据类型

系统接收以下几种核心数据：

| 数据类型 | 用途 | 必填字段 | 说明 |
|---------|------|---------|------|
| **Event** | 历史事件、科学实验等 | id, name, timestamp | 最基本的知识单元 |
| **CausalRelation** | 事件之间的因果关系 | source_id, target_id, relation_type, confidence | 连接事件的因果链 |
| **KnowledgeUnit** | 通用知识（理论、方法、概念等） | id, name, content, knowledge_type | 支持 8 种知识类型 |

### 1.1 知识类型说明

**重要**：系统不仅支持事件，还支持多种知识类型。例如《伤寒杂病论》可以归类为**理论**或**方法论**。

| 知识类型 | 英文名 | 用途 | 示例 |
|---------|--------|------|------|
| **事件** | EVENT | 历史事件、科学实验 | 商鞅变法、秦统一六国 |
| **理论** | THEORY | 科学理论、学术理论 | 《伤寒杂病论》、相对论 |
| **方法论** | METHODOLOGY | 研究方法、实践方法 | 中医诊疗方法、实验方法 |
| **概念** | CONCEPT | 基本概念、术语 | "伤寒"、"阴阳五行" |
| **规则** | RULE | 经验规则、启发式规则 | "望闻问切"诊断原则 |
| **模式** | PATTERN | 因果模式、行为模式 | "改革→强国→统一"模式 |
| **论证** | ARGUMENT | 论点、论据、论证过程 | 某学术观点的论证 |
| **因果关系** | CAUSAL_RELATION | 明确的因果链 | A 导致 B 的因果机制 |

---

## 2. 事件数据格式

### 2.1 JSON 格式示例

```json
{
  "id": "event_001",
  "name": "商鞅变法",
  "timestamp": -356,
  "location": "秦国（今陕西一带）",
  "participants": ["商鞅", "秦孝公"],
  "description": "公元前 356 年，商鞅在秦国推行变法，主要内容包括废井田、开阡陌、实行郡县制等",
  "event_type": "political_reform",
  "metadata": {
    "era": "战国时期",
    "dynasty": "秦国",
    "duration_years": 18
  },
  "evidence_sources": [
    "《史记·商君列传》",
    "《战国策·秦策》"
  ]
}
```

### 2.2 字段说明

| 字段 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `id` | string | ✅ | 事件唯一标识符，建议使用前缀 + 编号 | `"event_001"` |
| `name` | string | ✅ | 事件名称 | `"商鞅变法"` |
| `timestamp` | number/object | ✅ | 时间戳，可以是具体年份或模糊时间 | `-356` 或 `{"start": -356, "end": -338}` |
| `location` | string | ❌ | 地点 | `"秦国（今陕西一带）"` |
| `participants` | string[] | ❌ | 参与者列表 | `["商鞅", "秦孝公"]` |
| `description` | string | ❌ | 事件描述（建议 200-500 字） | `"公元前 356 年..."` |
| `event_type` | string | ❌ | 事件类型 | `"political_reform"` |
| `metadata` | object | ❌ | 其他元数据 | `{"era": "战国时期"}` |
| `evidence_sources` | string[] | ❌ | 证据来源列表 | `["《史记》"]` |

### 2.3 时间戳格式

#### 方式 1：明确年份

```json
"timestamp": -356  // 公元前 356 年
"timestamp": 1949  // 公元 1949 年
```

#### 方式 2：模糊时间范围

```json
"timestamp": {
  "start": -356,
  "end": -338,
  "is_approximate": true,
  "note": "变法持续时间"
}
```

#### 方式 3：朝代纪年

```json
"timestamp": {
  "dynasty": "秦",
  "era_name": "孝公时期",
  "year_in_era": 6,
  "gregorian_year": -356
}
```

### 2.4 事件类型推荐值

```
political_reform      - 政治改革
military_campaign     - 军事战役
economic_policy       - 经济政策
cultural_movement     - 文化运动
scientific_discovery  - 科学发现
technological_innovation - 技术创新
social_change         - 社会变革
diplomatic_event      - 外交事件
natural_disaster      - 自然灾害
other                 - 其他
```

---

## 3. 因果关系数据格式

### 3.1 JSON 格式示例

```json
{
  "source_id": "event_001",
  "target_id": "event_002",
  "relation_type": "causes",
  "confidence": 0.85,
  "evidence": [
    "《史记》记载商鞅变法使秦国富强",
    "现代历史学家分析变法与秦统一的关系"
  ],
  "reasoning_steps": [
    {
      "step": 1,
      "description": "商鞅变法增强了秦国经济实力",
      "basis": "废井田、开阡陌促进农业发展"
    },
    {
      "step": 2,
      "description": "经济实力转化为军事实力",
      "basis": "军功爵制激励士兵作战"
    },
    {
      "step": 3,
      "description": "秦国强盛为统一奠定基础",
      "basis": "秦国在变法后逐渐吞并六国"
    }
  ],
  "metadata": {
    "relation_strength": "strong",
    "time_lag_years": 100,
    "scholarly_consensus": "high"
  }
}
```

### 3.2 字段说明

| 字段 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `source_id` | string | ✅ | 原因事件 ID | `"event_001"` |
| `target_id` | string | ✅ | 结果事件 ID | `"event_002"` |
| `relation_type` | string | ✅ | 关系类型 | `"causes"` |
| `confidence` | number | ✅ | 置信度（0.0-1.0） | `0.85` |
| `evidence` | string[] | ❌ | 证据列表 | `["《史记》记载..."]` |
| `reasoning_steps` | object[] | ❌ | 推理步骤 | `[{step, description, basis}]` |
| `metadata` | object | ❌ | 其他元数据 | `{}` |

### 3.3 关系类型推荐值

```
causes      - 导致（直接因果）
enables     - 使能（创造条件）
prevents    - 阻止（负向因果）
influences  - 影响（间接影响）
correlates  - 相关（相关性，非因果）
precedes    - 先于（时间顺序，非因果）
```

### 3.4 置信度说明

| 置信度范围 | 说明 | 示例 |
|-----------|------|------|
| 0.9-1.0 | 极高置信度，学界共识 | "商鞅变法→秦国强盛" |
| 0.7-0.9 | 高置信度，多数支持 | "改革开放→经济增长" |
| 0.5-0.7 | 中等置信度，有争议 | "某政策→社会变化" |
| 0.3-0.5 | 低置信度，证据不足 | "假设性推测" |
| 0.0-0.3 | 极低置信度，基本否定 | "已被证伪的理论" |

---

## 4. 知识单元数据格式

### 4.0 古代文献示例（如《伤寒杂病论》）

**重要**：系统不仅支持事件，还支持古代文献、理论、方法等多种知识类型。

#### 示例 1：《伤寒杂病论》作为理论

```json
{
  "id": "theory_shanghan",
  "name": "伤寒杂病论",
  "content": "中医经典著作，由东汉张仲景所著。系统阐述了外感病（伤寒）和内科杂病的辨证论治原则，创立了六经辨证体系，奠定了中医临床学基础...",
  "knowledge_type": "theory",
  "confidence": 0.95,
  "verification_status": "verified",
  "sources": [
    {
      "type": "literature",
      "title": "《伤寒杂病论》",
      "author": "张仲景",
      "year": 200,
      "publisher": "东汉时期",
      "extra_info": {
        "original_title": "伤寒杂病论",
        "current_versions": ["宋版伤寒论", "金匮要略"]
      }
    }
  ],
  "metadata": {
    "domain": "中医学",
    "keywords": ["伤寒", "杂病", "六经辨证", "中医经典"],
    "language": "zh-CN",
    "historical_period": "东汉"
  }
}
```

#### 示例 2：中医诊疗方法

```json
{
  "id": "method_tcm_diagnosis",
  "name": "中医四诊法",
  "content": "中医诊断疾病的基本方法，包括望、闻、问、切四种诊法。望诊观察面色、舌苔等；闻诊听声音、嗅气味；问诊询问症状、病史；切诊把脉、按诊...",
  "knowledge_type": "methodology",
  "confidence": 0.92,
  "verification_status": "verified",
  "sources": [
    {
      "type": "literature",
      "title": "《黄帝内经》",
      "author": "黄帝",
      "year": -300
    }
  ],
  "metadata": {
    "domain": "中医学",
    "keywords": ["望闻问切", "诊断方法", "中医"],
    "application_scenarios": ["临床诊断", "疾病辨证"]
  }
}
```

#### 示例 3：中医概念

```json
{
  "id": "concept_shanghan",
  "name": "伤寒",
  "content": "中医病名，指外感风寒之邪引起的疾病。《伤寒论》中将伤寒分为太阳病、阳明病、少阳病、太阴病、少阴病、厥阴病六经病证...",
  "knowledge_type": "concept",
  "confidence": 0.90,
  "verification_status": "verified",
  "metadata": {
    "domain": "中医学",
    "category": "病证",
    "related_concepts": ["六经辨证", "外感病", "风寒"]
  }
}
```

### 4.1 JSON 格式示例（通用）

```json
{
  "id": "knowledge_001",
  "name": "改革强国论",
  "content": "通过深层次改革实现国家综合实力提升的理论。核心观点包括：1）制度改革是强国之本；2）改革需要顶层设计和渐进实施相结合；3）改革成功需要社会共识...",
  "knowledge_type": "theory",
  "evidence": [
    {
      "id": "evidence_001",
      "content": "商鞅变法使秦国从弱国变为强国",
      "type": "historical_record",
      "strength": 0.9,
      "source": {
        "type": "literature",
        "title": "《史记·商君列传》",
        "author": "司马迁",
        "year": -94
      },
      "supports": true,
      "confidence": 0.95
    }
  ],
  "confidence": 0.85,
  "verification_status": "partial",
  "sources": [
    {
      "type": "literature",
      "title": "《中国历代变法史》",
      "author": "王明",
      "year": 2010,
      "publisher": "人民出版社"
    }
  ],
  "relations": [
    {
      "type": "supports",
      "target_id": "knowledge_002",
      "description": "为制度创新理论提供支撑",
      "strength": 0.8
    }
  ],
  "permissions": {
    "allow_read": true,
    "allow_modify": false,
    "allow_delete": false,
    "protection_level": "medium"
  },
  "metadata": {
    "domain": "政治学",
    "keywords": ["改革", "强国", "制度创新"],
    "language": "zh-CN"
  }
}
```

### 4.2 字段说明

| 字段 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `id` | string | ✅ | 知识唯一标识符 | `"knowledge_001"` |
| `name` | string | ✅ | 知识名称 | `"改革强国论"` |
| `content` | string | ✅ | 知识内容（详细） | `"通过深层次改革..."` |
| `knowledge_type` | string | ✅ | 知识类型 | `"theory"` |
| `evidence` | object[] | ❌ | 证据列表 | `[{...}]` |
| `confidence` | number | ❌ | 置信度（默认 0.5） | `0.85` |
| `verification_status` | string | ❌ | 验证状态 | `"partial"` |
| `sources` | object[] | ❌ | 来源列表 | `[{...}]` |
| `relations` | object[] | ❌ | 关系列表 | `[{...}]` |
| `permissions` | object | ❌ | 权限配置 | `{...}` |
| `metadata` | object | ❌ | 元数据 | `{}` |

### 4.3 知识类型推荐值

```
event           - 事件（历史事件、科学实验等）
theory          - 理论（科学理论、社会理论等）
methodology     - 方法论（研究方法、分析方法等）
concept         - 概念（基本概念、术语等）
rule            - 规则（经验规则、启发式规则等）
pattern         - 模式（因果模式、行为模式等）
argument        - 论证（论点、论据、论证过程）
causal_relation - 因果关系（明确的因果链）
```

### 4.4 验证状态推荐值

```
unverified   - 未验证（新添加，尚未验证）
partial      - 部分验证（有支撑证据，但不充分）
verified     - 已验证（充分验证）
contested    - 有争议（存在相互矛盾的证据）
refuted      - 已被证伪（有充分反证）
```

---

## 5. 辅助数据结构

### 5.1 来源（Source）

```json
{
  "id": "source_001",
  "type": "literature",
  "title": "《史记·商君列传》",
  "author": "司马迁",
  "year": -94,
  "url": null,
  "doi": null,
  "pages": "卷 68",
  "publisher": "中华书局",
  "extra_info": {
    "original_year": -94,
    "edition": "2006 年版"
  }
}
```

**来源类型推荐值：**
```
literature  - 文献（书籍、论文等）
database    - 数据库
oral        - 口述历史
artifact    - 文物
other       - 其他
```

### 5.2 证据（Evidence）

```json
{
  "id": "evidence_001",
  "content": "《史记》记载：'商君之法，舍人无验者坐之'",
  "type": "historical_record",
  "strength": 0.9,
  "source": {
    "type": "literature",
    "title": "《史记》",
    "author": "司马迁"
  },
  "supports": true,
  "confidence": 0.95,
  "notes": "这是直接证据"
}
```

**证据类型推荐值：**
```
literature        - 文献证据
data              - 数据证据
experiment        - 实验证据
observation       - 观察证据
expert_opinion    - 专家意见
other             - 其他
```

### 5.3 关系（Relation）

```json
{
  "id": "relation_001",
  "type": "supports",
  "target_id": "knowledge_002",
  "description": "为制度创新理论提供历史案例支撑",
  "strength": 0.8,
  "notes": "跨时代支撑"
}
```

**关系类型推荐值：**
```
related    - 相关
supports   - 支持
conflicts  - 冲突
causes     - 因果
inherits   - 继承
other      - 其他
```

### 5.4 版本（Version）

```json
{
  "version": "1.0.0",
  "created_at": "2026-03-27T10:00:00",
  "modified_at": "2026-03-27T10:00:00",
  "modified_by": "user_001",
  "change_log": "初始版本",
  "previous_version": null
}
```

### 5.5 权限（Permissions）

```json
{
  "allow_read": true,
  "allow_add": true,
  "allow_modify": false,
  "allow_delete": false,
  "who_can_modify": ["admin_001", "admin_002"],
  "who_can_delete": ["admin_001"],
  "require_approval_for_modify": true,
  "require_approval_for_delete": true,
  "protection_level": "medium",
  "audit_log": true,
  "track_changes": true
}
```

**保护级别推荐值：**
```
low       - 低保护（可自由修改和删除）
medium    - 中保护（修改需要审批）
high      - 高保护（修改和删除都需要审批）
critical  - 关键保护（禁止修改和删除，只能读取）
```

---

## 6. 完整示例

### 6.1 古代文献知识体系（如《伤寒杂病论》）

```json
{
  "knowledge_units": [
    {
      "id": "tcm_theory_shanghan",
      "name": "《伤寒杂病论》",
      "content": "东汉张仲景所著中医经典，创立六经辨证体系，包括太阳病、阳明病、少阳病、太阴病、少阴病、厥阴病...",
      "knowledge_type": "theory",
      "confidence": 0.95,
      "verification_status": "verified",
      "sources": [
        {
          "type": "literature",
          "title": "《伤寒杂病论》",
          "author": "张仲景",
          "year": 200
        }
      ],
      "metadata": {
        "domain": "中医学",
        "keywords": ["六经辨证", "伤寒", "杂病"]
      }
    },
    {
      "id": "tcm_method_sizhen",
      "name": "中医四诊法",
      "content": "望闻问切四种诊断方法。望诊观面色舌苔；闻诊听声嗅味；问诊询症状病史；切诊把脉按诊...",
      "knowledge_type": "methodology",
      "confidence": 0.92,
      "verification_status": "verified",
      "metadata": {
        "domain": "中医学",
        "keywords": ["望闻问切", "诊断"]
      }
    },
    {
      "id": "tcm_concept_liujing",
      "name": "六经辨证",
      "content": "《伤寒论》的核心理论，将外感病分为太阳、阳明、少阳、太阴、少阴、厥阴六经病证...",
      "knowledge_type": "concept",
      "confidence": 0.90,
      "verification_status": "verified",
      "relations": [
        {
          "type": "related",
          "target_id": "tcm_theory_shanghan",
          "description": "出自《伤寒杂病论》",
          "strength": 1.0
        }
      ]
    }
  ]
}
```

### 6.2 历史事件 + 因果关系

```json
{
  "events": [
    {
      "id": "event_001",
      "name": "商鞅变法",
      "timestamp": -356,
      "location": "秦国",
      "description": "商鞅在秦国推行变法",
      "event_type": "political_reform",
      "evidence_sources": ["《史记》"]
    },
    {
      "id": "event_002",
      "name": "秦统一六国",
      "timestamp": -221,
      "location": "中国",
      "description": "秦始皇统一六国，建立秦朝",
      "event_type": "military_campaign",
      "evidence_sources": ["《史记》"]
    }
  ],
  "causal_relations": [
    {
      "source_id": "event_001",
      "target_id": "event_002",
      "relation_type": "enables",
      "confidence": 0.85,
      "evidence": ["《史记》记载", "现代历史分析"],
      "reasoning_steps": [
        {
          "step": 1,
          "description": "变法增强秦国实力",
          "basis": "废井田、开阡陌"
        },
        {
          "step": 2,
          "description": "实力转化为军事优势",
          "basis": "军功爵制"
        }
      ]
    }
  ]
}
```

### 6.2 理论知识

```json
{
  "id": "theory_001",
  "name": "制度创新理论",
  "content": "制度创新是推动社会发展的核心动力。该理论认为：1）制度是约束人类行为的规则体系；2）制度创新可以改变激励机制；3）好的制度创新促进社会发展...",
  "knowledge_type": "theory",
  "evidence": [
    {
      "content": "商鞅变法通过制度创新使秦国强大",
      "type": "historical_record",
      "strength": 0.9,
      "supports": true,
      "confidence": 0.95
    },
    {
      "content": "改革开放通过制度创新促进中国经济增长",
      "type": "data",
      "strength": 0.85,
      "supports": true,
      "confidence": 0.9
    }
  ],
  "confidence": 0.88,
  "verification_status": "partial",
  "sources": [
    {
      "type": "literature",
      "title": "《制度经济学》",
      "author": "诺斯",
      "year": 1990
    }
  ],
  "metadata": {
    "domain": "经济学",
    "keywords": ["制度", "创新", "发展"]
  }
}
```

---

## 7. 数据提交指南

### 7.1 文件格式

- ✅ **推荐**: JSON 文件（`.json`）
- ✅ **支持**: CSV 文件（`.csv`，需符合特定格式）
- ❌ **不支持**: Word、PDF、Excel（需先转换为 JSON/CSV）

### 7.2 文件命名

```
{数据类型}_{日期}_{描述}.json

示例:
events_20260327_商鞅变法.json
relations_20260327_战国因果链.json
knowledge_20260327_制度创新理论.json
```

### 7.3 编码要求

- ✅ **必须**: UTF-8 编码
- ❌ **禁止**: GBK、GB2312 等其他编码

### 7.4 数据质量检查清单

提交前请检查：

- [ ] 所有必填字段都已填写
- [ ] ID 格式正确且不重复
- [ ] 时间戳格式正确
- [ ] 置信度在 0.0-1.0 范围内
- [ ] 枚举字段使用推荐值
- [ ] JSON 格式有效（可用 JSON 验证器检查）
- [ ] 文件使用 UTF-8 编码
- [ ] 中文内容无乱码

### 7.5 提交方式

```bash
# 方式 1: Git 提交
git add data/events_20260327_商鞅变法.json
git commit -m "添加商鞅变法事件数据"
git push

# 方式 2: 邮件发送
发送到：data@example.com
主题：数据提交 - 商鞅变法
附件：JSON 文件

# 方式 3: 在线表单
访问：https://example.com/data-submission
上传文件并填写元数据
```

### 7.6 常见错误

❌ **错误 1**: ID 重复
```json
// 错误：两个事件使用相同 ID
{"id": "event_001", "name": "商鞅变法"}
{"id": "event_001", "name": "秦统一六国"}

// 正确：使用不同 ID
{"id": "event_001", "name": "商鞅变法"}
{"id": "event_002", "name": "秦统一六国"}
```

❌ **错误 2**: 置信度超出范围
```json
// 错误：置信度>1
{"confidence": 1.5}

// 正确：0.0-1.0
{"confidence": 0.85}
```

❌ **错误 3**: 时间戳格式错误
```json
// 错误：字符串格式
{"timestamp": "公元前 356 年"}

// 正确：数字格式
{"timestamp": -356}
```

❌ **错误 4**: 因果关系 ID 不匹配
```json
// 错误：引用不存在的 ID
{"source_id": "event_999", "target_id": "event_001"}

// 正确：确保 ID 存在
{"source_id": "event_001", "target_id": "event_002"}
```

---

## 附录 A: 工具推荐

### JSON 编辑器
- [VS Code](https://code.visualstudio.com/) - 免费，支持 JSON 验证
- [JSON Editor Online](https://jsoneditoronline.org/) - 在线编辑

### JSON 验证
- [JSONLint](https://jsonlint.com/) - 在线验证
- VS Code 内置验证

### 编码转换
- [Notepad++](https://notepad-plus-plus.org/) - 可转换文件编码
- VS Code - 右下角切换编码

---

## 附录 B: 联系支持

如有疑问，请联系：
- 邮箱：support@example.com
- 文档：https://example.com/docs
- Issue: https://github.com/example/repo/issues

---

**文档结束**
