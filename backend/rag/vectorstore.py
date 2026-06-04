"""
RAG Vector Store — ChromaDB setup with HuggingFace embeddings.
Loads legal knowledge base documents and provides semantic search.
"""
import os
import chromadb
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

# Import knowledge base
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sample_docs.legal_knowledge_base import CONTRACT_TEMPLATE, NDA_TEMPLATE, LEGAL_REGULATIONS

CHROMA_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chroma_db")

_vectorstore = None


def get_embeddings():
    """Load HuggingFace sentence-transformers embeddings (runs locally, no API cost)."""
    return HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


def build_vectorstore() -> Chroma:
    """Build and persist ChromaDB vector store from legal knowledge base."""
    print("[RAG] Building ChromaDB vector store from legal knowledge base...")

    raw_docs = [
        Document(page_content=CONTRACT_TEMPLATE, metadata={"source": "contract_template", "type": "template"}),
        Document(page_content=NDA_TEMPLATE, metadata={"source": "nda_template", "type": "template"}),
        Document(page_content=LEGAL_REGULATIONS, metadata={"source": "legal_regulations", "type": "regulations"}),
    ]

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ". ", " "],
    )
    chunks = splitter.split_documents(raw_docs)
    print(f"[RAG] Split into {len(chunks)} chunks.")

    embeddings = get_embeddings()
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DB_PATH,
        collection_name="legal_knowledge",
    )
    print("[RAG] Vector store built and persisted.")
    return vectorstore


def get_vectorstore() -> Chroma:
    """Return existing or build new ChromaDB vector store (singleton pattern)."""
    global _vectorstore
    if _vectorstore is not None:
        return _vectorstore

    embeddings = get_embeddings()
    if os.path.exists(CHROMA_DB_PATH):
        print("[RAG] Loading existing ChromaDB vector store...")
        _vectorstore = Chroma(
            persist_directory=CHROMA_DB_PATH,
            embedding_function=embeddings,
            collection_name="legal_knowledge",
        )
    else:
        _vectorstore = build_vectorstore()

    return _vectorstore


def retrieve_relevant_context(query: str, k: int = 3) -> str:
    """Retrieve top-k relevant document chunks for a given query."""
    vectorstore = get_vectorstore()
    docs = vectorstore.similarity_search(query, k=k)
    context_parts = []
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get("source", "unknown")
        context_parts.append(f"[Source: {source}]\n{doc.page_content}")
    return "\n\n---\n\n".join(context_parts)
