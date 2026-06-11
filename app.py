"""
Streamlit demo app for GraphRAG vs Vector RAG comparison.
Run with: streamlit run app.py
"""

import os
import sys
import time
import tempfile
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, os.path.dirname(__file__))

st.set_page_config(
    page_title="GraphRAG — Org Knowledge Demo",
    page_icon="🔍",
    layout="wide",
)

# ── Node colours by type ──────────────────────────────────────────────────────
NODE_COLORS = {
    "Person":   "#4A90D9",   # blue
    "Project":  "#E8A838",   # orange
    "Skill":    "#5BB563",   # green
    "Document": "#9B59B6",   # purple
    "Decision": "#E74C3C",   # red
    "Tool":     "#1ABC9C",   # teal
}

# ── Cache pipelines so they only load once ────────────────────────────────────

@st.cache_resource(show_spinner="Loading pipelines...")
def load_pipelines():
    from src.graph_rag import GraphRAGPipeline
    from src.vector_rag import VectorRAGPipeline
    model = os.getenv("MODEL_NAME", "gpt-4o-mini")
    return GraphRAGPipeline(model_name=model), VectorRAGPipeline(model_name=model)

@st.cache_resource(show_spinner=False)
def load_kg():
    from src.knowledge_graph import OrgKnowledgeGraph
    return OrgKnowledgeGraph()

def build_pyvis(kg, highlight_ids=None):
    from pyvis.network import Network
    highlight_ids = set(highlight_ids or [])

    net = Network(height="600px", width="100%", bgcolor="#0e1117", font_color="white")
    net.barnes_hut(gravity=-8000, central_gravity=0.3, spring_length=120)

    for node_id, attrs in kg.graph.nodes(data=True):
        node_type = attrs.get("type", "Other")
        color = NODE_COLORS.get(node_type, "#aaaaaa")
        border = "#ffffff" if node_id in highlight_ids else color
        size = 22 if node_id in highlight_ids else 16
        label = attrs.get("name", node_id)

        # Build connection list for the tooltip
        connections = []
        for src, dst, edata in kg.graph.edges(data=True):
            detail = edata.get("role") or edata.get("purpose") or edata.get("proficiency") or ""
            if src == node_id:
                target_name = kg.graph.nodes[dst].get("name", dst)
                line = f"  {label} → {target_name}"
                if detail:
                    line += f"  ({detail})"
                connections.append(line)
            elif dst == node_id:
                src_name = kg.graph.nodes[src].get("name", src)
                line = f"  {src_name} → {label}"
                if detail:
                    line += f"  ({detail})"
                connections.append(line)

        conn_text = "\n".join(connections) if connections else "  No connections"
        title = f"{label} [{node_type}]\n\nConnections:\n{conn_text}"
        net.add_node(
            node_id, label=label, color={"background": color, "border": border},
            size=size, title=title, font={"size": 11},
        )

    for src, dst, data in kg.graph.edges(data=True):
        rel = data.get("relationship", "")
        highlighted = src in highlight_ids and dst in highlight_ids
        net.add_edge(
            src, dst, label=rel,
            color="#ffffff" if highlighted else "#555555",
            width=3 if highlighted else 1,
            font={"size": 9, "color": "#aaaaaa"},
            arrows="to",
        )

    html = net.generate_html()
    return html


# ── Sidebar ───────────────────────────────────────────────────────────────────

kg = load_kg()
stats = kg.get_stats()

with st.sidebar:
    st.header("Knowledge Graph")
    col1, col2 = st.columns(2)
    col1.metric("Nodes", stats["total_nodes"])
    col2.metric("Edges", stats["total_edges"])

    st.markdown("**Node types**")
    for node_type, count in stats["node_types"].items():
        color = NODE_COLORS.get(node_type, "#aaa")
        st.markdown(
            f'<span style="display:inline-block;width:12px;height:12px;'
            f'border-radius:50%;background:{color};margin-right:6px"></span>'
            f'**{node_type}** — {count}',
            unsafe_allow_html=True,
        )

    st.divider()
    st.markdown("**Example queries**")
    examples = [
        "Who worked on the last compliance audit and what tools did they use?",
        "What decisions were made during Project Shield?",
        "What skills does Bob Martinez have?",
        "Which engineers have Kubernetes expertise?",
        "Who should I talk to about machine learning?",
        "What documents came from the zero-trust decision?",
    ]
    for ex in examples:
        if st.button(ex, key=ex, use_container_width=True):
            st.session_state["query_input"] = ex


# ── Tabs ──────────────────────────────────────────────────────────────────────

tab_home, tab_query, tab_graph, tab_analysis = st.tabs(["Home", "Query", "Knowledge Graph", "Analysis"])


# ── Tab 0: Home ───────────────────────────────────────────────────────────────

with tab_home:
    st.title("GraphRAG for Organizational Knowledge")
    st.markdown(
        "This project models a company's internal knowledge as a **graph** and uses it "
        "to answer questions with AI. It then compares that approach against traditional "
        "vector search to show when each one works better."
    )

    st.divider()
    st.subheader("What's in the knowledge graph?")
    st.markdown(
        "The graph contains **28 nodes** and **41 edges** across 6 entity types. "
        "Each node is a real piece of organizational knowledge. Edges represent the relationships between them."
    )

    from src.org_data import NODES

    entity_sections = {
        "Person":   ("👤", "The people in the organization — their roles, departments, and skills."),
        "Project":  ("📁", "Initiatives the team has worked on, with status and outcomes."),
        "Skill":    ("🛠", "Technical and domain skills that people hold and projects require."),
        "Document": ("📄", "Reports, blueprints, and policy documents produced by projects."),
        "Decision": ("⚖️", "Strategic decisions made during projects, with rationale."),
        "Tool":     ("🔧", "Software and platforms used across projects."),
    }

    for entity_type, (icon, description) in entity_sections.items():
        color = NODE_COLORS[entity_type]
        nodes_of_type = [n for n in NODES if n["type"] == entity_type]

        st.markdown(
            f'<div style="border-left: 4px solid {color}; padding: 10px 16px; '
            f'margin-bottom: 8px; background: #111;">'
            f'<span style="font-size:1.2rem">{icon}</span> '
            f'<strong style="color:{color}; font-size:1.1rem">{entity_type}s</strong> '
            f'<span style="color:#aaa; font-size:0.9rem">— {description}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

        cols = st.columns(len(nodes_of_type))
        for col, node in zip(cols, nodes_of_type):
            role = node.get("role") or node.get("category") or node.get("status") or node.get("date") or node.get("created") or ""
            col.markdown(
                f'<div style="background:#1a1a1a; border-radius:8px; padding:10px; text-align:center; height:80px;">'
                f'<div style="color:{color}; font-weight:bold; font-size:0.85rem">{node["name"]}</div>'
                f'<div style="color:#888; font-size:0.75rem; margin-top:4px">{role}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        st.markdown("<div style='margin-bottom:16px'></div>", unsafe_allow_html=True)

    st.divider()
    st.subheader("How it works")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**GraphRAG** — *Graph Retrieval-Augmented Generation*")
        st.markdown(
            "1. Extract entity names from your question\n"
            "2. Look them up in the knowledge graph\n"
            "3. Traverse connected nodes (2 hops)\n"
            "4. Send the subgraph as context to the LLM\n"
            "5. LLM answers using the structured relationships"
        )
    with c2:
        st.markdown("**Vector RAG** — *Semantic Search*")
        st.markdown(
            "1. Convert your question into a number (embedding)\n"
            "2. Find the most similar document chunks\n"
            "3. Return the top matches by cosine similarity\n"
            "4. Send those chunks as context to the LLM\n"
            "5. LLM answers using the retrieved text"
        )
    st.info("Head to the **Query** tab to ask a question and see both approaches answer side by side.")


# ── Tab 1: Query ──────────────────────────────────────────────────────────────

with tab_query:
    st.title("GraphRAG for Organizational Knowledge")
    st.caption("Compare **GraphRAG** (LangGraph + NetworkX) vs **Vector RAG** (ChromaDB + sentence-transformers) on the same query.")

    query = st.text_input(
        "Ask a question about the organization",
        placeholder="e.g. Who worked on the compliance audit and what tools did they use?",
        key="query_input",
    )
    run = st.button("Run both pipelines", type="primary", disabled=not query)

    if run and query:
        graph_rag, vector_rag = load_pipelines()
        col_g, col_v = st.columns(2)

        with col_g:
            st.subheader("GraphRAG")
            st.caption("LangGraph pipeline · knowledge graph traversal")
            with st.spinner("Traversing graph..."):
                t0 = time.time()
                gr = graph_rag.query(query)
                gr_time = round(time.time() - t0, 2)
            st.success(gr["answer"])
            st.caption(f"⏱ {gr_time}s")
            with st.expander("Retrieved graph nodes"):
                st.write(gr["nodes_retrieved"])
            with st.expander("Entities extracted"):
                st.write(gr["entities_extracted"])
            with st.expander("Graph context sent to LLM"):
                st.code(gr["graph_context_preview"], language=None)

        with col_v:
            st.subheader("Vector RAG")
            st.caption("ChromaDB · sentence-transformers · semantic search")
            with st.spinner("Searching vector store..."):
                t0 = time.time()
                vr = vector_rag.query(query)
                vr_time = round(time.time() - t0, 2)
            st.info(vr["answer"])
            st.caption(f"⏱ {vr_time}s")
            with st.expander("Retrieved documents"):
                for doc in vr["retrieved_docs"]:
                    st.markdown(f"**{doc['name']}** · *{doc['type']}*")
                    st.code(doc["content"], language=None)
                    st.divider()

        # Highlight the retrieved nodes in the graph tab
        st.session_state["highlight_ids"] = gr.get("nodes_retrieved", [])

        st.info("Switch to the **Analysis** tab to see a full breakdown of when each approach wins.")


# ── Tab 2: Knowledge Graph ────────────────────────────────────────────────────

with tab_graph:
    st.title("Organizational Knowledge Graph")
    st.caption(
        "28 nodes · 41 edges · Drag to explore · Hover for details · "
        "Nodes highlighted in **white** were retrieved by the last query."
    )

    # Legend
    cols = st.columns(len(NODE_COLORS))
    for col, (node_type, color) in zip(cols, NODE_COLORS.items()):
        col.markdown(
            f'<div style="text-align:center">'
            f'<span style="display:inline-block;width:14px;height:14px;border-radius:50%;'
            f'background:{color}"></span> {node_type}</div>',
            unsafe_allow_html=True,
        )

    highlight_ids = st.session_state.get("highlight_ids", [])
    html = build_pyvis(kg, highlight_ids=highlight_ids)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".html", mode="w") as f:
        f.write(html)
        tmp_path = f.name

    with open(tmp_path, "r") as f:
        st.components.v1.html(f.read(), height=620, scrolling=False)

    if highlight_ids:
        st.caption(f"Highlighted nodes from last query: {', '.join(highlight_ids)}")


# ── Tab 3: Analysis ───────────────────────────────────────────────────────────

with tab_analysis:
    st.title("When Does Each Approach Win?")
    st.caption("A breakdown of GraphRAG vs Vector RAG based on the 10 benchmark queries run in this project.")

    st.divider()

    # ── Query comparison table ────────────────────────────────────────────────
    st.subheader("Benchmark Query Results")

    import pandas as pd
    rows = [
        ("Who worked on the compliance audit and what tools did they use?",     "Multi-hop relational",   "GraphRAG", "Needs 2 hops: Person→Project→Tool. Graph follows edges directly."),
        ("What decisions were made during Project Shield and who was involved?", "Multi-hop relational",   "GraphRAG", "Needs: Project→Decision and Project←Person in one traversal."),
        ("Which projects needed both security AND compliance skills?",           "Intersection",           "GraphRAG", "Graph finds projects where two different skill edges overlap."),
        ("What documents came from the zero-trust security decision?",          "Causal chain",           "GraphRAG", "Follows Decision→Document edge — vector search can't guarantee this path."),
        ("What skills does Bob Martinez have and which projects did he work on?","Entity fan-out",         "GraphRAG", "Direct fan-out from one known node — graph is fastest here."),
        ("Who decided to adopt the GDPR compliance program?",                   "Attribution chain",      "GraphRAG", "Reverse chain: Decision←Project←Person. Precise with graph, fragile with vectors."),
        ("Who should I talk to about machine learning and data pipelines?",      "Semantic expertise",     "Tie",      "Skill descriptions embed well — both approaches find Carol Johnson."),
        ("What cloud infrastructure automation tools do we use?",               "Category search",        "Tie",      "Tool descriptions match semantically — vector search is sufficient."),
        ("What is Project Nova and what is its current status?",                "Simple lookup",          "Tie",      "Single node retrieval — both approaches handle this equally well."),
        ("Which engineers have Kubernetes expertise?",                          "Reverse skill filter",   "GraphRAG", "Reverse traversal: Skill←Person. Graph is exact; vector search approximates."),
    ]
    df = pd.DataFrame(rows, columns=["Query", "Type", "Winner", "Why GraphRAG wins / ties"])
    df.index = df.index + 1

    def color_winner(val):
        if val == "GraphRAG":
            return "background-color: #1a3a1a; color: #5BB563"
        return "background-color: #1a1a3a; color: #4A90D9"

    st.dataframe(
        df.style.applymap(color_winner, subset=["Winner"]),
        use_container_width=True,
        height=420,
    )

    st.divider()

    # ── Detailed breakdown ────────────────────────────────────────────────────
    col_g, col_v = st.columns(2)

    with col_g:
        st.subheader("GraphRAG wins when...")
        cases = [
            ("Multi-hop traversal",    "Q1", "Audit → Project Phoenix → Splunk SIEM requires following 2 typed edges. Vector RAG would need both facts to appear in the same chunk."),
            ("Attribution chains",     "Q6", "'Who decided GDPR adoption?' requires walking backwards: Decision ← Project ← Person. The graph makes this a simple 2-hop query."),
            ("Intersection queries",   "Q3", "Finding projects that need BOTH security AND compliance means joining two sets of edges — exactly what graphs are built for."),
            ("Reverse relationships",  "Q10","'Which engineers know Kubernetes?' is a reverse edge lookup. In a graph: Skill ← HAS_SKILL ← Person. In vectors: approximate match only."),
            ("Exact attribution",      "Q5", "Bob Martinez's skills and projects are stored as direct edges. No semantic approximation — just traverse the node."),
        ]
        for title, query_id, explanation in cases:
            with st.expander(f"**{title}** (Q{query_id[-1]})"):
                st.write(explanation)

    with col_v:
        st.subheader("Vector RAG is competitive when...")
        cases = [
            ("Semantic expertise",     "Q7", "'Who knows machine learning and data pipelines?' — the skill descriptions embed well enough that semantic search finds Carol Johnson reliably."),
            ("Category searches",      "Q8", "'Cloud infrastructure automation tools' — AWS and Terraform descriptions match this phrase semantically, no graph traversal needed."),
            ("Simple lookups",         "Q9", "'What is Project Nova?' — a single document retrieval. Both approaches return the same Project Nova description."),
            ("Paraphrased queries",    "—",  "If someone asks 'who handles regulatory stuff?' instead of 'who has Regulatory Compliance skill?', vector RAG handles the paraphrase better."),
            ("Incomplete graphs",      "—",  "If the knowledge graph is missing nodes or edges, vector RAG still works on whatever text is available."),
        ]
        for title, query_id, explanation in cases:
            label = f"**{title}** ({query_id})" if query_id != "—" else f"**{title}**"
            with st.expander(label):
                st.write(explanation)

    st.divider()

    # ── Key insight ───────────────────────────────────────────────────────────
    st.subheader("Core insight")
    st.markdown("""
| | GraphRAG | Vector RAG |
|---|---|---|
| **Retrieval method** | Traverse typed edges in a knowledge graph | Cosine similarity on embeddings |
| **Best for** | Relational, multi-hop, attribution queries | Semantic, fuzzy, exploratory queries |
| **Precision** | High — follows exact relationships | Medium — approximates by similarity |
| **Speed** | Slower (extra LLM call to extract entities) | Faster (single embedding lookup) |
| **Requires** | A maintained, structured knowledge graph | Just raw text documents |
| **Explainability** | High — you can show the exact path taken | Low — why this chunk matched is opaque |

> **Real production systems** often combine both: use the graph for known entity queries,
> fall back to vector search for open-ended or exploratory questions.
""")
