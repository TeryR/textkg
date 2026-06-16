# PostgreSQL 跨 Schema 查询示例

**最后更新**: 2026-03-27  
**版本**: 1.0.0

---

## 🎯 架构说明

```
PostgreSQL (causal_db)
├── books schema       ← 文献数据
│   ├── books 表
│   └── sections 表
│
├── causal schema      ← 因果数据
│   ├── events 表
│   └── relations 表
│
└── knowledge schema   ← 知识数据
    ├── knowledge 表
    └── relations 表
```

所有数据在**同一个数据库**，通过 **schema** 隔离，支持跨 schema JOIN 查询。

---

## 📚 查询示例

### 示例 1：查询某本书的知识和因果链

```python
import psycopg2
from psycopg2 import sql

# 连接数据库
conn = psycopg2.connect(
    "postgresql://user:pass@localhost:5432/causal_db"
)
cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

# 查询《伤寒论》中的知识及其因果链
cursor.execute("""
    SELECT 
        b.title AS book_title,
        b.author AS book_author,
        b.category AS book_category,
        s.title AS section_title,
        k.name AS knowledge_name,
        k.knowledge_type,
        k.content AS knowledge_content,
        k.confidence
    FROM books.books b
    JOIN books.sections s ON b.id = s.book_id
    JOIN knowledge.knowledge k ON s.id = k.source_id
    WHERE b.category = '医藏'
    AND b.dynasty = '东汉'
    ORDER BY b.title, s."order"
""")

for row in cursor.fetchall():
    print(f"书籍：{row['book_title']}")
    print(f"章节：{row['section_title']}")
    print(f"知识：{row['knowledge_name']} ({row['knowledge_type']})")
    print(f"置信度：{row['confidence']}")
    print(f"内容：{row['knowledge_content'][:100]}...")
    print("-" * 80)
```

### 示例 2：查询某理论的文献来源

```python
# 查询"六经辨证"理论的文献来源
cursor.execute("""
    SELECT 
        k.name AS theory_name,
        k.content AS theory_content,
        b.title AS source_book,
        b.author AS source_author,
        b.dynasty AS source_dynasty,
        s.title AS source_section,
        s.content AS source_text
    FROM knowledge.knowledge k
    JOIN books.sections s ON k.source_id = s.id
    JOIN books.books b ON s.book_id = b.id
    WHERE k.name = '六经辨证'
    AND k.knowledge_type = 'THEORY'
""")

for row in cursor.fetchall():
    print(f"理论：{row['theory_name']}")
    print(f"来源：{row['source_book']} · {row['source_author']} ({row['source_dynasty']})")
    print(f"章节：{row['source_section']}")
    print(f"原文：{row['source_text'][:200]}...")
    print("-" * 80)
```

### 示例 3：查询因果关系链（跨文献）

```python
# 查询某个因果链，包含文献来源
cursor.execute("""
    WITH RECURSIVE causal_chain AS (
        -- 起点：某个事件
        SELECT 
            e.id,
            e.name,
            e.description,
            0 AS depth,
            ARRAY[e.id] AS path
        FROM causal.events e
        WHERE e.name = '商鞅变法'
        
        UNION ALL
        
        -- 递归：查找因果关系
        SELECT 
            e_next.id,
            e_next.name,
            e_next.description,
            cc.depth + 1,
            cc.path || e_next.id
        FROM causal_chain cc
        JOIN causal.relations r ON cc.id = r.source_id
        JOIN causal.events e_next ON r.target_id = e_next.id
        WHERE cc.depth < 5  -- 限制深度
        AND e_next.id != ALL(cc.path)  -- 避免循环
    )
    SELECT 
        cc.name AS event_name,
        cc.description AS event_description,
        cc.depth AS chain_depth,
        k.name AS related_knowledge,
        b.title AS source_book
    FROM causal_chain cc
    LEFT JOIN knowledge.knowledge k ON cc.id = k.source_id
    LEFT JOIN books.sections s ON k.source_id = s.id
    LEFT JOIN books.books b ON s.book_id = b.id
    ORDER BY cc.depth, cc.id
""")

for row in cursor.fetchall():
    indent = "  " * row['chain_depth']
    print(f"{indent}→ {row['event_name']} (深度：{row['chain_depth']})")
    if row['related_knowledge']:
        print(f"{indent}   知识：{row['related_knowledge']}")
    if row['source_book']:
        print(f"{indent}   来源：{row['source_book']}")
```

### 示例 4：统计查询（跨 schema）

```python
# 统计各朝代医藏文献中的知识数量
cursor.execute("""
    SELECT 
        b.dynasty,
        COUNT(DISTINCT b.id) AS book_count,
        COUNT(DISTINCT s.id) AS section_count,
        COUNT(DISTINCT k.id) AS knowledge_count,
        AVG(k.confidence) AS avg_confidence
    FROM books.books b
    LEFT JOIN books.sections s ON b.id = s.book_id
    LEFT JOIN knowledge.knowledge k ON s.id = k.source_id
    WHERE b.category = '医藏'
    GROUP BY b.dynasty
    ORDER BY knowledge_count DESC
""")

print(f"{'朝代':<10} {'书籍数':<8} {'章节数':<8} {'知识数':<8} {'平均置信度':<10}")
print("-" * 60)

for row in cursor.fetchall():
    print(f"{row['dynasty']:<10} {row['book_count']:<8} {row['section_count']:<8} {row['knowledge_count']:<8} {row['avg_confidence']:.2f}")
```

### 示例 5：全文搜索（跨 schema）

```python
# 搜索包含"太阳病"的文献和相关知识
cursor.execute("""
    SELECT 
        'book' AS result_type,
        b.title AS title,
        s.content AS content,
        NULL AS knowledge_type,
        ts_rank(to_tsvector('simple', s.content), plainto_tsquery('simple', '太阳病')) AS relevance
    FROM books.sections s
    JOIN books.books b ON s.book_id = b.id
    WHERE to_tsvector('simple', s.content) @@ plainto_tsquery('simple', '太阳病')
    
    UNION ALL
    
    SELECT 
        'knowledge' AS result_type,
        k.name AS title,
        k.content AS content,
        k.knowledge_type,
        ts_rank(to_tsvector('simple', k.content), plainto_tsquery('simple', '太阳病')) AS relevance
    FROM knowledge.knowledge k
    WHERE to_tsvector('simple', k.content) @@ plainto_tsquery('simple', '太阳病')
    
    ORDER BY relevance DESC
    LIMIT 20
""")

for row in cursor.fetchall():
    print(f"类型：{row['result_type']}")
    print(f"标题：{row['title']}")
    if row['knowledge_type']:
        print(f"知识类型：{row['knowledge_type']}")
    print(f"内容：{row['content'][:100]}...")
    print(f"相关度：{row['relevance']:.4f}")
    print("-" * 80)
```

---

## 🔧 在 Python 代码中使用

### 创建查询辅助类

```python
from generic_causal_architecture.books import PostgreSQLBookStorage
from generic_causal_architecture.knowledge import KnowledgeStorage

class CrossSchemaQuery:
    """跨 schema 查询工具类"""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
    
    def _get_connection(self):
        import psycopg2
        return psycopg2.connect(self.database_url)
    
    def get_book_knowledge(self, book_id: str):
        """获取某本书的所有知识"""
        with self._get_connection() as conn:
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    b.title AS book_title,
                    s.title AS section_title,
                    k.name AS knowledge_name,
                    k.knowledge_type,
                    k.content,
                    k.confidence
                FROM books.books b
                JOIN books.sections s ON b.id = s.book_id
                JOIN knowledge.knowledge k ON s.id = k.source_id
                WHERE b.id = %s
                ORDER BY s."order"
            """, (book_id,))
            
            return cursor.fetchall()
    
    def get_knowledge_sources(self, knowledge_name: str):
        """获取某个知识的文献来源"""
        with self._get_connection() as conn:
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            
            cursor.execute("""
                SELECT 
                    k.name,
                    k.knowledge_type,
                    b.title AS book_title,
                    b.author,
                    b.dynasty,
                    s.title AS section_title,
                    s.content AS source_text
                FROM knowledge.knowledge k
                JOIN books.sections s ON k.source_id = s.id
                JOIN books.books b ON s.book_id = b.id
                WHERE k.name = %s
            """, (knowledge_name,))
            
            return cursor.fetchall()
    
    def get_causal_chain_with_sources(self, start_event: str):
        """获取因果链及其文献来源"""
        with self._get_connection() as conn:
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            
            cursor.execute("""
                WITH RECURSIVE causal_chain AS (
                    SELECT e.id, e.name, e.description, 0 AS depth, ARRAY[e.id] AS path
                    FROM causal.events e
                    WHERE e.name = %s
                    
                    UNION ALL
                    
                    SELECT e_next.id, e_next.name, e_next.description, cc.depth + 1, cc.path || e_next.id
                    FROM causal_chain cc
                    JOIN causal.relations r ON cc.id = r.source_id
                    JOIN causal.events e_next ON r.target_id = e_next.id
                    WHERE cc.depth < 5
                    AND e_next.id != ALL(cc.path)
                )
                SELECT cc.*, k.name AS knowledge_name, b.title AS book_title
                FROM causal_chain cc
                LEFT JOIN knowledge.knowledge k ON cc.id = k.source_id
                LEFT JOIN books.sections s ON k.source_id = s.id
                LEFT JOIN books.books b ON s.book_id = b.id
                ORDER BY cc.depth
            """, (start_event,))
            
            return cursor.fetchall()

# 使用示例
query_tool = CrossSchemaQuery(
    "postgresql://user:pass@localhost:5432/causal_db"
)

# 查询某本书的知识
knowledge_list = query_tool.get_book_knowledge("book_shanghan_001")
for k in knowledge_list:
    print(f"{k['knowledge_name']} ({k['knowledge_type']}): {k['content'][:50]}...")

# 查询某个知识的来源
sources = query_tool.get_knowledge_sources("六经辨证")
for s in sources:
    print(f"来源：{s['book_title']} · {s['author']} ({s['dynasty']})")
```

---

## 🎯 优势总结

### 1. **统一管理**
- ✅ 所有数据在一个数据库
- ✅ 一个连接串访问所有数据
- ✅ 备份简单（pg_dump 一次搞定）

### 2. **跨表查询**
- ✅ 支持 JOIN 查询
- ✅ 支持子查询
- ✅ 支持视图

### 3. **性能优化**
- ✅ 共享连接池
- ✅ 共享缓存
- ✅ 共享索引

### 4. **数据一致性**
- ✅ 跨 schema 事务
- ✅ 外键约束
- ✅ 触发器

---

## 📊 实际应用场景

### 场景 1：知识验证

```python
# 验证某个知识的可信度
cursor.execute("""
    SELECT 
        k.name,
        k.confidence,
        COUNT(DISTINCT b.id) AS source_count,
        STRING_AGG(DISTINCT b.dynasty, ', ') AS dynasties
    FROM knowledge.knowledge k
    JOIN books.sections s ON k.source_id = s.id
    JOIN books.books b ON s.book_id = b.id
    WHERE k.name = %s
    GROUP BY k.id
""", (knowledge_name,))

row = cursor.fetchone()
print(f"知识：{row['name']}")
print(f"置信度：{row['confidence']}")
print(f"来源数量：{row['source_count']}")
print(f"朝代分布：{row['dynasties']}")
```

**逻辑**：如果一个知识被多个朝代的多本书引用，可信度更高。

### 场景 2：因果推断的证据链

```python
# 查询某个因果推断的所有证据
cursor.execute("""
    SELECT 
        r.source_id,
        r.target_id,
        r.confidence AS relation_confidence,
        k.name AS knowledge_name,
        b.title AS book_title,
        b.dynasty AS book_dynasty
    FROM causal.relations r
    LEFT JOIN knowledge.knowledge k ON r.evidence @> k.id::text
    LEFT JOIN books.sections s ON k.source_id = s.id
    LEFT JOIN books.books b ON s.book_id = b.id
    WHERE r.source_id = %s AND r.target_id = %s
""", (cause_id, effect_id))

evidence_list = cursor.fetchall()
print(f"因果链：{cause_id} → {effect_id}")
print(f"证据数量：{len(evidence_list)}")
for e in evidence_list:
    print(f"  - {e['knowledge_name']} (来源：{e['book_title']} · {e['book_dynasty']})")
```

### 场景 3：文献影响力分析

```python
# 分析某本书对后世的影响
cursor.execute("""
    SELECT 
        b.title,
        COUNT(DISTINCT k.id) AS knowledge_count,
        COUNT(DISTINCT r.id) AS causal_relation_count,
        STRING_AGG(DISTINCT k.knowledge_type, ', ') AS knowledge_types
    FROM books.books b
    JOIN books.sections s ON b.id = s.book_id
    JOIN knowledge.knowledge k ON s.id = k.source_id
    LEFT JOIN causal.relations r ON k.id::text = ANY(r.evidence)
    WHERE b.id = %s
    GROUP BY b.id
""", (book_id,))

row = cursor.fetchone()
print(f"书籍：{row['title']}")
print(f"提取知识：{row['knowledge_count']} 个")
print(f"参与因果链：{row['causal_relation_count']} 条")
print(f"知识类型：{row['knowledge_types']}")
```

---

## 💡 最佳实践

### 1. 使用视图简化查询

```sql
-- 创建视图
CREATE VIEW books.knowledge_with_sources AS
SELECT 
    k.id,
    k.name,
    k.knowledge_type,
    k.content,
    k.confidence,
    b.title AS book_title,
    b.author AS book_author,
    b.dynasty AS book_dynasty,
    s.title AS section_title
FROM knowledge.knowledge k
JOIN books.sections s ON k.source_id = s.id
JOIN books.books b ON s.book_id = b.id;

-- 使用视图
SELECT * FROM books.knowledge_with_sources
WHERE book_category = '医藏'
AND knowledge_type = 'THEORY';
```

### 2. 使用存储过程优化性能

```sql
-- 创建函数
CREATE OR REPLACE FUNCTION books.get_book_influence(book_id_param TEXT)
RETURNS TABLE(
    knowledge_count BIGINT,
    relation_count BIGINT,
    avg_confidence NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(DISTINCT k.id),
        COUNT(DISTINCT r.id),
        AVG(k.confidence)
    FROM books.sections s
    JOIN books.books b ON s.book_id = b.id
    JOIN knowledge.knowledge k ON s.id = k.source_id
    LEFT JOIN causal.relations r ON k.id::text = ANY(r.evidence)
    WHERE b.id = book_id_param;
END;
$$ LANGUAGE plpgsql;

-- 使用函数
SELECT * FROM books.get_book_influence('book_shanghan_001');
```

### 3. 使用物化视图加速统计

```sql
-- 创建物化视图
CREATE MATERIALIZED VIEW books.stats_by_category AS
SELECT 
    b.category,
    COUNT(DISTINCT b.id) AS book_count,
    COUNT(DISTINCT s.id) AS section_count,
    COUNT(DISTINCT k.id) AS knowledge_count,
    AVG(k.confidence) AS avg_confidence
FROM books.books b
LEFT JOIN books.sections s ON b.id = s.book_id
LEFT JOIN knowledge.knowledge k ON s.id = k.source_id
GROUP BY b.category;

-- 刷新物化视图
REFRESH MATERIALIZED VIEW books.stats_by_category;

-- 查询（非常快）
SELECT * FROM books.stats_by_category
WHERE category = '医藏';
```

---

**这就是 PostgreSQL 方案的真正优势：所有数据在一个数据库，想怎么查就怎么查！** 🎉
