# textkg

**Turn text into a queryable knowledge graph** — extract entities and relations with an LLM, then walk the graph with confidence-decayed chain reasoning.

This is a small, honest library. It does two things and stops there:

1. **Store** entities and relations (in-memory, JSON-serializable)
2. **Walk** them: trace chains, find paths between two entities, discover relations implied by transitivity

The LLM extraction itself lives in `prototype/` as a Streamlit demo, because extraction quality is a property of the model and the prompt — not a property of this library.

---

## What this is — and what it is not

**It is:**
- A text → entities + relations → chain-reasoning pipeline
- A confidence-decayed graph traversal engine
- A starting point you can adapt to novels, reports, meeting notes, legal text

**It is NOT:**
- A causal-inference engine. There is no do-calculus, no confounder
  identification, no structural causal model. "causes" here is just an edge
  label the LLM produced. Chain propagation is graph reachability with a
  sign-flip rule for "prevents", not a statistical claim.
- A database backend. Memory + JSON only. If you need PostgreSQL/pgvector,
  that belongs in your project, not here.

---

## Quick start

```python
from textkg import MemoryStorage, GraphReasoner

store = MemoryStorage()
store.add_entity_relation("raise taxes", "public anger", "causes", 0.8)
store.add_entity_relation("public anger", "protests", "causes", 0.7)

reasoner = GraphReasoner(store)
reasoner.load()

# Trace everything reachable from an entity
for chain in reasoner.trace("raise taxes"):
    print(chain.to_dict())
    # raise taxes -> public anger -> protests, confidence=0.515

# Discover relations implied by chains but not stored directly
for inf in reasoner.discover():
    print(inf.to_dict())
    # source=raise taxes, target=protests, relation_type=causes, confidence=0.515
```

## Installation

The core library has one dependency (`networkx`). The prototype's LLM extraction
and the Streamlit UI are **optional extras** — install only what you need.

```bash
# 1. Core library only (chain reasoning over a store you fill yourself)
pip install networkx

# 2. Core + LLM extraction (prototype/pipeline.py, dspy_extractor, llm_extractor)
pip install -e ".[extract]"      # adds openai + dspy

# 3. Core + Streamlit web UI (prototype/app.py)
pip install -e ".[app]"          # adds streamlit + pyvis + python-docx + pypdf2

# 4. Everything (extract + app UI)
pip install -e ".[extract,app]"
```

> If you skipped step 3/4, the network-graph tab in the web UI will show
> `pyvis not installed` — that's expected. Install `[app]` to fix it.

Run the tests to confirm the install:

```bash
python tests/test_smoke.py
```

### From raw text (LLM extraction)

The prototype pipeline chunks a document, asks an LLM to extract
entities/events/relations, then loads them into a store:

```bash
# Install the extract extra first:  pip install -e ".[extract]"
# Set your API key:  set OPENAI_API_KEY=sk-...   (Windows)
#                    export OPENAI_API_KEY=sk-... (macOS/Linux)
python prototype/pipeline.py path/to/novel.txt --model gpt-4o-mini
# then in the interactive prompt: trace <entity> | between <a> <b> | search <kw>
```

Or run the web UI (needs the `[app]` extra):

```bash
streamlit run prototype/app.py
```

---

## How chain reasoning works

A chain propagates through edges with this rule set:

| Edge type     | Propagates? |
|---------------|-------------|
| `causes`      | yes         |
| `enables`     | yes         |
| `prevents`    | yes (flips sign on odd counts) |
| `correlates`  | **no** — correlation is not causation, it blocks the chain |

Confidence along a chain decays so long shaky chains fall away:

```
chain_conf = product(link.confidence) × 0.92^(length - 1),  capped at 0.95
```

Chains below `0.40` confidence are dropped. Discovery skips relations that
already exist directly in the store.

---

## Project layout

```
textkg/                 # the library (~600 lines)
├── types.py            # Entity, Relation, Chain, InferredRelation
├── storage.py          # MemoryStorage (entities + relations, JSON save/load)
└── graph_reasoner.py   # GraphReasoner (trace / trace_between / discover)

prototype/              # text → graph demo (Streamlit + CLI)
├── app.py              # web UI
├── pipeline.py         # CLI: text → extract → store → query
├── dspy_extractor.py   # DSPy-based extraction (narrative + enterprise modes)
└── llm_extractor.py    # plain OpenAI-compatible extraction

docs/
└── archive/            # historical design notes from earlier iterations
```

---

## Why this exists

This project went through an earlier, over-ambitious phase as a "generic causal
architecture" with dozens of modules, multiple storage backends, a game SDK, and
a multi-agent simulator. Most of that was scaffolding around a small core. This
repo is the core, stripped back to what actually does something useful, with the
scope narrowed to a claim that holds up: **text in, queryable graph out.**

The earlier design notes are kept under `docs/archive/` for reference.
