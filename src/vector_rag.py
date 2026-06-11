"""
Traditional vector-based RAG pipeline.
Embeds all knowledge graph nodes as documents, retrieves by semantic similarity,
then answers with an LLM.
"""

import chromadb
from openai import OpenAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from typing import List, Dict, Any

from src.org_data import NODES, EDGES


_NODE_INDEX: Dict[str, Dict] = {n["id"]: n for n in NODES}


def _node_to_document(node: Dict) -> Document:
    """Convert a knowledge graph node to a LangChain Document."""
    parts = [
        f"Type: {node['type']}",
        f"Name: {node['name']}",
        f"Description: {node.get('description', '')}",
    ]
    if node["type"] == "Person":
        parts.append(f"Role: {node.get('role', '')}")
        parts.append(f"Department: {node.get('department', '')}")
    elif node["type"] in ("Skill", "Tool"):
        parts.append(f"Category: {node.get('category', '')}")
    elif node["type"] == "Project":
        parts.append(f"Status: {node.get('status', '')}")

    outgoing = [
        f"{node['name']} --{e['relationship']}--> {_NODE_INDEX[dst]['name']} ({e.get('role', e.get('purpose', e.get('proficiency', '')))})"
        for src, dst, e in EDGES
        if src == node["id"] and dst in _NODE_INDEX
    ]
    incoming = [
        f"{_NODE_INDEX[src]['name']} --{e['relationship']}--> {node['name']} ({e.get('role', e.get('purpose', e.get('proficiency', '')))})"
        for src, dst, e in EDGES
        if dst == node["id"] and src in _NODE_INDEX
    ]
    all_rels = outgoing + incoming
    if all_rels:
        parts.append("Relationships: " + " | ".join(all_rels[:8]))

    return Document(
        page_content="\n".join(parts),
        metadata={"id": node["id"], "type": node["type"], "name": node["name"]},
    )


class VectorRAGPipeline:
    def __init__(self, model_name: str = "gpt-4o-mini"):
        self.model_name = model_name
        self.client = OpenAI()
        print("  Loading sentence-transformer embeddings (first run downloads ~90 MB)...")
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
        )
        self.vector_store = self._build_vector_store()

    def _build_vector_store(self) -> Chroma:
        docs = [_node_to_document(n) for n in NODES]
        chroma_client = chromadb.EphemeralClient()
        return Chroma.from_documents(
            documents=docs,
            embedding=self.embeddings,
            client=chroma_client,
            collection_name="org_knowledge",
        )

    def retrieve(self, query: str, k: int = 6) -> List[Document]:
        return self.vector_store.similarity_search(query, k=k)

    def answer(self, query: str, docs: List[Document]) -> str:
        context = "\n\n".join(
            f"[Doc {i}]\n{doc.page_content}" for i, doc in enumerate(docs, 1)
        )
        prompt = (
            "You are an organizational knowledge assistant.\n"
            "Use the retrieved documents below to answer the question.\n\n"
            "Rules:\n"
            "- Always name specific people (full names), projects, tools, and decisions from the context.\n"
            "- Include roles where mentioned (e.g. 'Frank Liu, Compliance Lead').\n"
            "- Include tool purposes where mentioned (e.g. 'Splunk SIEM for security log analysis').\n"
            "- If multiple people or items are relevant, list all of them.\n"
            "- Do not give vague answers like 'several tools were used' — name them.\n"
            "- If the context is insufficient, say exactly what is missing.\n\n"
            f"RETRIEVED DOCUMENTS:\n{context}\n\n"
            f"QUESTION: {query}"
        )
        resp = self.client.chat.completions.create(
            model=self.model_name,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.choices[0].message.content

    def query(self, question: str, k: int = 6) -> Dict[str, Any]:
        docs = self.retrieve(question, k=k)
        answer = self.answer(question, docs)
        return {
            "question": question,
            "answer": answer,
            "retrieved_docs": [
                {
                    "name": d.metadata.get("name"),
                    "type": d.metadata.get("type"),
                    "content": d.page_content,
                }
                for d in docs
            ],
            "num_retrieved": len(docs),
        }
