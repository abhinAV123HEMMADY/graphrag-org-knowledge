"""
Organizational Knowledge Graph backed by NetworkX.
Provides construction, search, subgraph traversal, and context formatting.
"""

import networkx as nx
from typing import List, Dict, Any, Set, Optional

from src.org_data import NODES, EDGES


class OrgKnowledgeGraph:
    def __init__(self):
        self.graph = nx.DiGraph()
        self._build_graph()

    def _build_graph(self) -> None:
        for node in NODES:
            node_id = node["id"]
            attrs = {k: v for k, v in node.items() if k != "id"}
            self.graph.add_node(node_id, **attrs)
        for src, dst, attrs in EDGES:
            self.graph.add_edge(src, dst, **attrs)

    def get_node(self, node_id: str) -> Optional[Dict]:
        if node_id in self.graph:
            return {"id": node_id, **self.graph.nodes[node_id]}
        return None

    def search_nodes(self, query: str) -> List[Dict]:
        """Score every node by keyword overlap with query; return sorted results."""
        query_lower = query.lower()
        query_words = [w for w in query_lower.split() if len(w) > 2]
        scored: List[tuple] = []

        for node_id, attrs in self.graph.nodes(data=True):
            name = attrs.get("name", "").lower()
            desc = attrs.get("description", "").lower()
            role = attrs.get("role", "").lower()
            score = 0

            if query_lower in name:
                score += 4
            for word in query_words:
                if word in name:
                    score += 2
                if word in desc or word in role:
                    score += 1

            if score > 0:
                scored.append((score, node_id, attrs))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [{"id": nid, **attrs} for _, nid, attrs in scored]

    def get_subgraph(self, seed_node_ids: List[str], hops: int = 2) -> Dict[str, Any]:
        """Return all nodes and edges within `hops` of the seed nodes."""
        visited: Set[str] = set()
        frontier = [nid for nid in seed_node_ids if nid in self.graph]

        for _ in range(hops):
            next_frontier: List[str] = []
            for nid in frontier:
                if nid not in visited:
                    visited.add(nid)
                    next_frontier.extend(self.graph.successors(nid))
                    next_frontier.extend(self.graph.predecessors(nid))
            frontier = next_frontier

        # Ensure seeds are always included
        visited.update(nid for nid in seed_node_ids if nid in self.graph)

        nodes = {nid: {"id": nid, **self.graph.nodes[nid]} for nid in visited}
        edges = [
            {
                "source": src,
                "target": dst,
                "source_name": self.graph.nodes[src].get("name", src),
                "target_name": self.graph.nodes[dst].get("name", dst),
                **data,
            }
            for src, dst, data in self.graph.edges(data=True)
            if src in visited and dst in visited
        ]
        return {"nodes": nodes, "edges": edges}

    def format_subgraph_as_text(self, subgraph: Dict[str, Any]) -> str:
        """Render a subgraph dict as structured natural language for LLM context."""
        lines = ["=== KNOWLEDGE GRAPH CONTEXT ==="]

        # Group nodes by type
        by_type: Dict[str, List[Dict]] = {}
        for node in subgraph["nodes"].values():
            by_type.setdefault(node.get("type", "Other"), []).append(node)

        for node_type, nodes in sorted(by_type.items()):
            lines.append(f"\n--- {node_type.upper()}S ---")
            for node in nodes:
                name = node.get("name", node["id"])
                role = node.get("role", node.get("category", node.get("status", "")))
                desc = node.get("description", "")
                header = f"  * {name}"
                if role:
                    header += f" [{role}]"
                lines.append(header)
                if desc:
                    lines.append(f"    {desc[:180]}")

        if subgraph["edges"]:
            lines.append("\n--- RELATIONSHIPS ---")
            for edge in subgraph["edges"]:
                rel = edge.get("relationship", "CONNECTED_TO")
                detail_keys = ("role", "purpose", "proficiency", "contribution", "doc_type", "rationale")
                detail = next((edge[k] for k in detail_keys if k in edge and edge[k]), "")
                line = f"  {edge['source_name']} --[{rel}]--> {edge['target_name']}"
                if detail:
                    line += f"  ({detail})"
                lines.append(line)

        return "\n".join(lines)

    def get_stats(self) -> Dict[str, Any]:
        type_counts: Dict[str, int] = {}
        for _, attrs in self.graph.nodes(data=True):
            t = attrs.get("type", "Unknown")
            type_counts[t] = type_counts.get(t, 0) + 1
        return {
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "node_types": type_counts,
        }
