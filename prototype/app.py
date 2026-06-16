"""
Text → Graph — Minimal Web UI

Streamlit app. Upload text, see entities & relations as an interactive network.

Run:
    streamlit run prototype/app.py
"""

import streamlit as st
import sys, os, json, tempfile, hashlib
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(page_title="文本→图谱", layout="wide")

# ---- 界面文案 ----
T = {
    "title": "文本 → 图谱",
    "subtitle": "上传任意文档，AI 自动提取结构化脉络——谁、做了什么、何时、为什么——生成可浏览的知识地图。",
    "api_config": "API 配置",
    "api_key": "API Key",
    "api_key_help": "DeepSeek 或 OpenAI 兼容的密钥。已保存到本地，下次自动填充。",
    "base_url": "Base URL",
    "model": "模型",
    "doc_lang": "文档语言",
    "doc_lang_zh": "中文",
    "doc_lang_en": "English",
    "doc_lang_mixed": "中英混合",
    "doc_type": "文档类型",
    "doc_type_narrative": "叙事文学（小说、故事、文章）",
    "doc_type_enterprise": "企业公文（红头文件、报告、政策）",
    "chunk_size": "分块大小（字符数）",
    "cost_note": "每块调用 3 次 API。DeepSeek 约 ¥0.07/块。",
    "cache_count": "缓存：{n} 份已提取结果",
    "clear_cache": "清空缓存",
    "input_method": "输入方式",
    "paste_text": "粘贴文本",
    "upload_file": "上传文件",
    "upload_types": "上传（.txt .md .docx .pdf）",
    "paste_placeholder": "至少粘贴几个段落...",
    "extract_btn": "提取 → 分析",
    "extracting": "正在提取文档结构...",
    "extract_success": "提取完成：{e} 个实体，{v} 个事件，{r} 条关系",
    "extract_fail": "提取失败：{err}",
    "tab_story": "时间线",
    "tab_chars": "实体",
    "tab_graph": "关系网络",
    "tab_raw": "原始数据",
    "no_data": "请先导入文本并点击「提取 → 分析」。",
    "no_events": "未提取到事件。试试更长的文本或换一种文档类型。",
    "all_types": "全部",
    "search_placeholder": "输入名称聚焦...",
    "parsed": "已解析：{name}（{n} 字符）",
    "parse_fail": "文件解析失败：{err}",
    "story_total": "共 {n} 个事件 · {e} 个实体",
    "filter": "筛选",
    "participants_label": "参与者",
    "involved_label": "涉及",
}
L = T  # alias for existing code

st.title(L["title"])
st.caption(L["subtitle"])

# ---- Paths ----
PROTO_DIR = Path(__file__).parent
CACHE_DIR = PROTO_DIR / "cache"
APIKEY_FILE = PROTO_DIR / ".apikey"
CACHE_DIR.mkdir(exist_ok=True)

# ---- Init session state ----
for _key in ["extracted", "nodes", "edges", "group_colors", "doc_type", "doc_lang"]:
    if _key not in st.session_state:
        st.session_state[_key] = None if _key in ("extracted",) else []


# ---- File parsers ----
def parse_file(uploaded_file) -> str:
    """Parse .txt, .md, .docx, .pdf into plain text."""
    name = uploaded_file.name.lower()
    content = uploaded_file.read()

    if name.endswith(".txt") or name.endswith(".md"):
        return content.decode("utf-8", errors="replace")

    if name.endswith(".docx"):
        from io import BytesIO
        import docx
        doc = docx.Document(BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

    if name.endswith(".pdf"):
        from io import BytesIO
        from PyPDF2 import PdfReader
        reader = PdfReader(BytesIO(content))
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
        return "\n".join(pages)

    raise ValueError(f"Unsupported: {name}. Supported: .txt, .md, .docx, .pdf")


# ---- API Key persistence ----
def _load_apikey() -> str:
    """Load saved API key from file, fallback to env var."""
    if APIKEY_FILE.exists():
        return APIKEY_FILE.read_text().strip()
    return os.getenv("OPENAI_API_KEY", "")


def _save_apikey(key: str):
    APIKEY_FILE.write_text(key.strip())


# ---- Extraction engine (cached resource) ----
@st.cache_resource
def get_extractor(_api_key, _base_url, _model_name, _mode, _language):
    from prototype.dspy_extractor import DSPyExtractor
    ext = DSPyExtractor(api_key=_api_key, base_url=_base_url, model=_model_name,
                        mode=_mode, language=_language)
    return ext


# ---- Sidebar: Config ----
with st.sidebar:
    st.header(L["api_config"])

    saved_key = _load_apikey()
    api_key = st.text_input(
        L["api_key"], value=saved_key, type="password",
        help=L["api_key_help"], key="apikey_input",
    )
    if api_key and api_key != saved_key:
        _save_apikey(api_key)

    base_url = st.text_input(L["base_url"], value=os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com"))
    model = st.selectbox(L["model"], ["deepseek-chat", "gpt-4o-mini", "gpt-4o"], index=0)

    doc_lang = st.selectbox(
        L["doc_lang"],
        ["zh", "en", "mixed"],
        format_func=lambda v: L[f"doc_lang_{v}"],
    )

    doc_type = st.radio(
        L["doc_type"],
        ["narrative", "enterprise"],
        format_func=lambda v: L[f"doc_type_{v}"],
    )

    chunk_size = st.slider(L["chunk_size"], 2000, 8000, 4000)

    st.divider()
    st.caption(L["cost_note"])
    st.caption(L["cache_count"].format(n=len(list(CACHE_DIR.glob("*.json")))))
    if st.button(L["clear_cache"], use_container_width=True):
        import shutil
        shutil.rmtree(CACHE_DIR, ignore_errors=True)
        CACHE_DIR.mkdir(exist_ok=True)
        st.rerun()


# ---- Extract with disk cache ----
def extract_with_cache(extractor, text: str) -> dict:
    """Run extraction, using disk cache to avoid re-extracting the same text."""
    text_hash = hashlib.md5(text.encode("utf-8")).hexdigest()
    cache_path = CACHE_DIR / f"{text_hash}.json"

    # Return cached result if exists
    if cache_path.exists():
        st.info(f"Loaded from cache (saved {cache_path.stat().st_mtime:.0f})")
        return json.loads(cache_path.read_text(encoding="utf-8"))

    # Run extraction
    result = extractor.extract(text, max_chars=len(text))
    result = extractor.normalize(result)

    # Save to cache
    cache_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


# ---- Build graph from results ----
def build_graph_data(result):
    """Convert extraction result to nodes & edges for visualization."""
    nodes = []
    edges = []
    node_ids = set()

    for ent in result.get("entities", []):
        name = ent.get("name", "")
        if not name or name in node_ids:
            continue
        node_ids.add(name)
        etype = ent.get("type", "other")
        nodes.append({
            "id": name,
            "label": name,
            "title": f"[{etype}] {name}<br>{ent.get('description', '')}",
            "group": etype,
            "shape": "dot" if etype == "person" else "box" if etype == "event" else "diamond",
        })

    for evt in result.get("events", []):
        name = evt.get("name", "")
        if not name or name in node_ids:
            continue
        node_ids.add(name)
        nodes.append({
            "id": name,
            "label": name,
            "title": f"[event] {name}<br>{evt.get('summary', '')}<br>Time: {evt.get('time_hint', '?')}",
            "group": "event",
            "shape": "triangle",
        })

    group_colors = {
        "person": "#4A90D9",
        "organization": "#7B68EE",
        "location": "#2ECC71",
        "project": "#F39C12",
        "event": "#E74C3C",
        "concept": "#1ABC9C",
        "item": "#95A5A6",
        "other": "#BDC3C7",
        "department": "#7B68EE",
        "policy": "#F39C12",
        "document": "#E67E22",
        "data_point": "#1ABC9C",
        "external": "#95A5A6",
    }

    edge_colors = {
        "causes": "#E74C3C",
        "enables": "#2ECC71",
        "prevents": "#E91E63",
        "participates_in": "#3498DB",
        "owns": "#F39C12",
        "belongs_to": "#9B59B6",
        "opposes": "#E74C3C",
        "correlates": "#95A5A6",
    }

    for rel in result.get("relations", []):
        src = rel.get("source", "")
        tgt = rel.get("target", "")
        rtype = rel.get("relation_type", "correlates")
        conf = rel.get("confidence", 0.5)
        evidence = rel.get("evidence", "")

        if not src or not tgt:
            continue

        edges.append({
            "from": src,
            "to": tgt,
            "label": rtype,
            "title": f"{src} → {rtype} → {tgt}<br>conf: {conf}<br>{evidence}",
            "color": edge_colors.get(rtype, "#999"),
            "width": max(1, conf * 5),
        })

    return nodes, edges, group_colors


# ---- Helpers for timeline & character views ----

def _relations_for(edges, name):
    """Get all relations involving a name."""
    outgoing = [(e, "out") for e in edges if e["from"] == name]
    incoming = [(e, "in") for e in edges if e["to"] == name]
    return incoming, outgoing


def _causal_icon(rtype):
    icons = {"causes": "→", "enables": "⇢", "prevents": "⊘", "participates_in": "∈",
             "owns": "♦", "belongs_to": "⊂", "opposes": "≠", "correlates": "~"}
    return icons.get(rtype, "→")


# ---- Main UI ----

# Import section (always visible above tabs)
input_method = st.radio(L["input_method"], [L["paste_text"], L["upload_file"]], horizontal=True)

text_content = ""
if input_method == L["paste_text"]:
    text_content = st.text_area(L["paste_text"], height=200, placeholder=L["paste_placeholder"])
else:
    uploaded = st.file_uploader(L["upload_types"], type=["txt", "md", "docx", "pdf"])
    if uploaded:
        try:
            text_content = parse_file(uploaded)
            st.caption(L["parsed"].format(name=uploaded.name, n=f"{len(text_content):,}"))
        except Exception as e:
            st.error(L["parse_fail"].format(err=e))

run_col, _ = st.columns([2, 5])
with run_col:
    extract_btn = st.button(L["extract_btn"], type="primary", use_container_width=True,
                            disabled=not (text_content.strip() and api_key))

if extract_btn and text_content.strip() and api_key:
    with st.spinner(L["extracting"]):
        try:
            extractor = get_extractor(api_key, base_url, model, doc_type, doc_lang)
            result = extract_with_cache(extractor, text_content)

            st.session_state["extracted"] = result
            st.session_state["text"] = text_content
            st.session_state["_saved_doc_type"] = doc_type

            nodes, edges, group_colors = build_graph_data(result)
            st.session_state["nodes"] = nodes
            st.session_state["edges"] = edges
            st.session_state["group_colors"] = group_colors

            n_ents = len(result.get("entities", []))
            n_evts = len(result.get("events", []))
            n_rels = len(result.get("relations", []))
            st.success(L["extract_success"].format(e=n_ents, v=n_evts, r=n_rels))
            st.rerun()
        except Exception as e:
            st.error(L["extract_fail"].format(err=e))

st.divider()

# ---- Result Tabs ----
tab_story, tab_chars, tab_graph, tab_raw = st.tabs(
    [L["tab_story"], L["tab_chars"], L["tab_graph"], L["tab_raw"]]
)

# ====== TAB 1: TIMELINE ======
with tab_story:
    if not st.session_state.get("extracted"):
        st.info(L["no_data"])
    else:
        result = st.session_state["extracted"]
        edges = st.session_state["edges"]
        is_enterprise = st.session_state.get("_saved_doc_type") == "enterprise"
        events = sorted(result.get("events", []),
                       key=lambda e: e.get("time_hint", "zzz"))

        if not events:
            st.warning(L["no_events"])

        for i, evt in enumerate(events):
            name = evt.get("name", f"Event {i+1}")
            summary = evt.get("summary", "")
            participants = evt.get("participants", [])
            time_hint = evt.get("time_hint", "?")

            # Event card
            with st.container():
                cols = st.columns([0.08, 0.92])
                with cols[0]:
                    st.markdown(f"<div style='text-align:center;font-size:24px;color:#E74C3C'>●</div>",
                                unsafe_allow_html=True)
                with cols[1]:
                    st.markdown(f"### {name}")
                    st.caption(f"⏱ {time_hint}")
                    st.write(summary)

                    # Participants / involved entities as tags
                    if participants:
                        label = L["involved_label"] if is_enterprise else L["participants_label"]
                        colors = {"person": "#4A90D9", "department": "#7B68EE", "organization": "#7B68EE",
                                  "policy": "#F39C12", "project": "#F39C12", "document": "#E67E22",
                                  "data_point": "#1ABC9C", "external": "#95A5A6"}
                        # Look up entity types for color
                        entity_type_map = {e["name"]: e.get("type","other") for e in result.get("entities", [])}
                        tag_html = " ".join(
                            f"<span style='background:{colors.get(entity_type_map.get(p,'other'),'#4A90D9')};"
                            f"color:#fff;padding:2px 8px;border-radius:10px;font-size:13px;margin-right:4px'>{p}</span>"
                            for p in participants
                        )
                        st.markdown(f"**{label}** {tag_html}", unsafe_allow_html=True)

                # Relations for this event
                incoming, outgoing = _relations_for(edges, name)
                if incoming or outgoing:
                    cols2 = st.columns([0.08, 0.92])
                    with cols2[0]:
                        st.write("")
                    with cols2[1]:
                        for e, _ in incoming:
                            st.caption(f"↑ **{e['from']}** {_causal_icon(e['label'])} {e['label']}")
                        for e, _ in outgoing:
                            st.caption(f"↓ {_causal_icon(e['label'])} {e['label']} → **{e['to']}**")

                if i < len(events) - 1:
                    st.markdown(
                        "<div style='text-align:center;color:#ccc;font-size:20px'>|</div>",
                        unsafe_allow_html=True,
                    )

        st.divider()
        st.caption(L["story_total"].format(n=len(events), e=len(result.get("entities", []))))

# ====== TAB 2: ENTITIES ======
with tab_chars:
    if not st.session_state.get("extracted"):
        st.info(L["no_data"])
    else:
        result = st.session_state["extracted"]
        edges = st.session_state["edges"]
        entities = result.get("entities", [])

        # Group by type
        by_type = {}
        for ent in entities:
            t = ent.get("type", "other")
            by_type.setdefault(t, []).append(ent)

        type_labels = {
            "person": "人物", "organization": "组织", "location": "地点",
            "project": "项目", "event": "事件", "concept": "概念",
            "item": "物品", "other": "其他",
            "department": "部门", "policy": "政策", "document": "文件",
            "data_point": "数据", "external": "外部",
        }

        sel_type = st.selectbox(L["filter"], ["all"] + list(by_type.keys()),
                                format_func=lambda t: type_labels.get(t, t) if t != "all" else L["all_types"])

        to_show = list(by_type.items()) if sel_type == "all" else [(sel_type, by_type[sel_type])]

        for etype, elist in to_show:
            if not elist:
                continue
            st.subheader(type_labels.get(etype, etype))
            cols = st.columns(3)
            for j, ent in enumerate(elist):
                with cols[j % 3]:
                    name = ent.get("name", "?")
                    desc = ent.get("description", "")
                    incoming, outgoing = _relations_for(edges, name)
                    n_rels = len(incoming) + len(outgoing)

                    with st.expander(f"{name}" + (f" ({n_rels})" if n_rels else "")):
                        st.caption(desc)
                        if n_rels:
                            for e, d in incoming[:5]:
                                st.caption(f"← **{e['from']}** [{e['label']}]")
                            for e, d in outgoing[:5]:
                                st.caption(f"→ [{e['label']}] **{e['to']}**")

# ====== TAB 3: NETWORK GRAPH ======
with tab_graph:
    if not st.session_state.get("nodes"):
        st.info(L["no_data"])
    else:
        nodes = st.session_state["nodes"]
        edges = st.session_state["edges"]
        group_colors = st.session_state["group_colors"]

        search = st.text_input("Search", placeholder=L["search_placeholder"], key="graph_search")

        filtered_nodes = nodes
        filtered_edges = edges
        highlight_node = None

        if search:
            search_lower = search.lower()
            matched_ids = set()
            for n in nodes:
                if search_lower in n["id"].lower() or search_lower in n.get("title", "").lower():
                    matched_ids.add(n["id"])
                    if highlight_node is None:
                        highlight_node = n["id"]

            if matched_ids:
                neighbor_ids = set()
                for e in edges:
                    if e["from"] in matched_ids:
                        neighbor_ids.add(e["to"])
                    if e["to"] in matched_ids:
                        neighbor_ids.add(e["from"])
                all_ids = matched_ids | neighbor_ids
                filtered_nodes = [n for n in nodes if n["id"] in all_ids]
                filtered_edges = [e for e in edges if e["from"] in all_ids and e["to"] in all_ids]

        try:
            from pyvis.network import Network
        except ImportError:
            st.error("pyvis not installed. Run: pip install pyvis")
            st.stop()

        net = Network(height="600px", width="100%", bgcolor="#ffffff", font_color="#333")
        net.set_options("""
        {
          "nodes": {"font": {"size": 14}, "borderWidth": 1},
          "edges": {
            "arrows": {"to": {"enabled": true, "scaleFactor": 0.6}},
            "smooth": {"type": "curvedCW", "roundness": 0.2},
            "font": {"size": 10, "align": "middle"}
          },
          "physics": {
            "barnesHut": {"gravitationalConstant": -3000, "springLength": 200, "springConstant": 0.01},
            "stabilization": {"iterations": 200}
          },
          "interaction": {"hover": true, "navigationButtons": true}
        }
        """)

        added = set()
        for n in filtered_nodes:
            color = group_colors.get(n["group"], "#BDC3C7")
            border = "#000" if n["id"] == highlight_node else color
            size = 35 if n["id"] == highlight_node else 20
            net.add_node(
                n["id"], label=n["label"], title=n["title"],
                color={"background": color, "border": border},
                shape=n.get("shape", "dot"), size=size,
            )
            added.add(n["id"])

        for e in filtered_edges:
            if e["from"] in added and e["to"] in added:
                net.add_edge(
                    e["from"], e["to"], title=e["title"],
                    label=e["label"], color=e["color"], width=e["width"],
                )

        with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w", encoding="utf-8") as f:
            net.save_graph(f.name)
            html_path = f.name

        with open(html_path, "r", encoding="utf-8") as f:
            html = f.read()
        os.unlink(html_path)

        st.components.v1.html(html, height=650, scrolling=True)

        st.caption("Groups: " + " | ".join(
            f'<span style="color:{c}">●</span> {g}' for g, c in sorted(group_colors.items())
        ))

# ====== TAB 4: RAW DATA ======
with tab_raw:
    if "extracted" not in st.session_state:
        st.info("Import and extract text first (Import tab)")
    else:
        result = st.session_state["extracted"]
        st.json(result)
