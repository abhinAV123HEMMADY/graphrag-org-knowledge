"""
GraphRAG pipeline using LangGraph as the orchestration state machine.

Pipeline stages:
  extract_entities -> retrieve_subgraph -> format_context -> generate_answer

Each stage is a LangGraph node that reads/writes GraphRAGState.
"""

import json
from openai import OpenAI
from typing import TypedDict, List, Optional
from langgraph.graph import StateGraph, END

from src.knowledge_graph import OrgKnowledgeGraph


# ── State ─────────────────────────────────────────────────────────────────────

class GraphRAGState(TypedDict):
    query: str
    extracted_entities: List[str]
    retrieved_node_ids: List[str]
    graph_context: str
    answer: str
    error: Optional[str]


# ── Pipeline class ─────────────────────────────────────────────────────────────

class GraphRAGPipeline:
    def __init__(self, model_name: str = "gpt-4o-mini"):
        self.model_name = model_name
        self.client = OpenAI()
        self.knowledge_graph = OrgKnowledgeGraph()
        self.app = self._compile_workflow()

    # ── Workflow construction ──────────────────────────────────────────────────

    def _compile_workflow(self):
        wf = StateGraph(GraphRAGState)

        wf.add_node("extract_entities", self._extract_entities)
        wf.add_node("retrieve_subgraph", self._retrieve_subgraph)
        wf.add_node("format_context", self._format_context)
        wf.add_node("generate_answer", self._generate_answer)

        wf.set_entry_point("extract_entities")
        wf.add_edge("extract_entities", "retrieve_subgraph")
        wf.add_edge("retrieve_subgraph", "format_context")
        wf.add_edge("format_context", "generate_answer")
        wf.add_edge("generate_answer", END)

        return wf.compile()

    # ── Node implementations ───────────────────────────────────────────────────

    def _extract_entities(self, state: GraphRAGState) -> GraphRAGState:
        """Use an LLM to extract entity names and keywords from the query."""
        query = state["query"]
        prompt = (
            "Extract entities and keywords from this organizational query that could "
            "match people, projects, skills, tools, documents, or decisions.\n\n"
            f'Query: "{query}"\n\n'
            "Return ONLY a JSON object with two keys:\n"
            '  "entities": list of specific names (e.g. "Alice Chen", "Project Titan", "Splunk")\n'
            '  "keywords": list of general domain words (e.g. "compliance", "security", "machine learning")\n\n'
            'Example: {"entities": ["Project Phoenix"], "keywords": ["compliance", "audit", "tools"]}'
        )
        try:
            resp = self.client.chat.completions.create(
                model=self.model_name,
                max_tokens=256,
                messages=[{"role": "user", "content": prompt}],
            )
            raw = resp.choices[0].message.content.strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1].lstrip("json").strip()
            parsed = json.loads(raw)
            entities = parsed.get("entities", []) + parsed.get("keywords", [])
        except Exception as exc:
            stop = {"what", "who", "when", "where", "which", "that", "this",
                    "they", "were", "have", "does", "work", "the", "and",
                    "for", "with", "how", "did", "used"}
            entities = [w for w in query.lower().split() if len(w) > 3 and w not in stop]
            state = {**state, "error": str(exc)}

        return {**state, "extracted_entities": entities}

    def _retrieve_subgraph(self, state: GraphRAGState) -> GraphRAGState:
        """Map extracted entities to graph nodes via keyword search."""
        found: set = set()
        for entity in state["extracted_entities"]:
            for node in self.knowledge_graph.search_nodes(entity)[:3]:
                found.add(node["id"])

        if not found:
            for entity in state["extracted_entities"]:
                for word in entity.split():
                    if len(word) > 3:
                        for node in self.knowledge_graph.search_nodes(word)[:2]:
                            found.add(node["id"])

        return {**state, "retrieved_node_ids": list(found)}

    def _format_context(self, state: GraphRAGState) -> GraphRAGState:
        """Expand to a 2-hop subgraph and render as text."""
        node_ids = state["retrieved_node_ids"]
        if not node_ids:
            context = "No relevant nodes found in the knowledge graph for this query."
        else:
            subgraph = self.knowledge_graph.get_subgraph(node_ids, hops=2)
            context = self.knowledge_graph.format_subgraph_as_text(subgraph)
        return {**state, "graph_context": context}

    def _generate_answer(self, state: GraphRAGState) -> GraphRAGState:
        """Generate the final answer from the graph context."""
        prompt = (
            "You are an organizational knowledge assistant with access to a structured "
            "knowledge graph of people, projects, skills, tools, documents, and decisions.\n\n"
            f"KNOWLEDGE GRAPH CONTEXT:\n{state['graph_context']}\n\n"
            "Using only the relationships and entities shown above, answer the question "
            "precisely. Name specific people, projects, tools, and decisions.\n\n"
            f"QUESTION: {state['query']}"
        )
        resp = self.client.chat.completions.create(
            model=self.model_name,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        return {**state, "answer": resp.choices[0].message.content}

    # ── Public interface ───────────────────────────────────────────────────────

    def query(self, question: str) -> dict:
        initial: GraphRAGState = {
            "query": question,
            "extracted_entities": [],
            "retrieved_node_ids": [],
            "graph_context": "",
            "answer": "",
            "error": None,
        }
        result = self.app.invoke(initial)
        ctx = result["graph_context"]
        return {
            "question": question,
            "answer": result["answer"],
            "entities_extracted": result["extracted_entities"],
            "nodes_retrieved": result["retrieved_node_ids"],
            "graph_context_preview": ctx[:600] + ("..." if len(ctx) > 600 else ""),
            "error": result.get("error"),
        }
