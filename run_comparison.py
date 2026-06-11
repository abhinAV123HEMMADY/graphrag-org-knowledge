#!/usr/bin/env python3
"""
GraphRAG for Organizational Knowledge — main entry point.

Quick start:
    pip install -r requirements.txt
    cp .env.example .env          # add your ANTHROPIC_API_KEY
    python run_comparison.py

Output:
    results/comparison_results.json  — full answers + analysis from both pipelines
"""

import os
import sys

from dotenv import load_dotenv

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    print("ERROR: OPENAI_API_KEY not set. Add it to your .env file.")
    sys.exit(1)

from src.knowledge_graph import OrgKnowledgeGraph
from src.graph_rag import GraphRAGPipeline
from src.vector_rag import VectorRAGPipeline
from src.comparison import run_comparison, TEST_QUERIES


def main() -> None:
    model = os.getenv("MODEL_NAME", "gpt-4o-mini")

    print("\nGraphRAG for Organizational Knowledge")
    print("=" * 40)

    # Print graph stats before anything else
    kg = OrgKnowledgeGraph()
    stats = kg.get_stats()
    print(f"\nKnowledge graph loaded:")
    print(f"  Nodes : {stats['total_nodes']}  ({stats['node_types']})")
    print(f"  Edges : {stats['total_edges']}")
    print(f"\nLLM model : {model}")

    print("\nInitializing pipelines...")
    graph_rag = GraphRAGPipeline(model_name=model)
    vector_rag = VectorRAGPipeline(model_name=model)

    run_comparison(
        graph_rag=graph_rag,
        vector_rag=vector_rag,
        queries=TEST_QUERIES,
        output_dir="results",
    )


if __name__ == "__main__":
    main()
