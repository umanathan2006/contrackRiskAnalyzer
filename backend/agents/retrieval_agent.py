"""
Document Retrieval Agent — RAG-powered context retrieval for legal analysis.
Queries ChromaDB vector store to find relevant legal precedents and templates.
"""
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.vectorstore import retrieve_relevant_context


def run_retrieval_agent(document_text: str) -> str:
    """
    Retrieves relevant legal context from the ChromaDB knowledge base
    using semantic similarity search against the uploaded document.

    Returns a string of concatenated relevant legal context chunks.
    """
    print("[RetrievalAgent] Querying vector store for relevant legal context...")

    # Extract a concise query from the document (first 500 chars as context)
    query_snippet = document_text[:500].strip()

    # Also search for specific legal concepts commonly found in contracts
    combined_query = f"{query_snippet} contract clauses obligations liability termination indemnification"

    context = retrieve_relevant_context(combined_query, k=4)
    print(f"[RetrievalAgent] Retrieved {len(context)} chars of context.")
    return context
