"""
Clause Detection Agent — Identifies and extracts key legal clauses from a contract.
Uses LangChain with Groq LLM (Llama 3.1).
"""
import os
import json
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

CLAUSE_DETECTION_PROMPT = """You are a senior legal expert specializing in contract analysis.

Your task is to identify and extract ALL important clauses from the following legal document.

For each clause found, provide:
- title: Short name of the clause
- content: Brief summary of what this clause says (2-3 sentences max)
- importance: One of "HIGH", "MEDIUM", or "LOW"

Mark as HIGH importance: Payment terms, Termination, Liability limitation, Indemnification, IP ownership, Non-compete, Confidentiality
Mark as MEDIUM importance: Dispute resolution, Governing law, Force majeure, Warranty
Mark as LOW importance: Notice provisions, General definitions, Miscellaneous

DOCUMENT:
{document_text}

RAG LEGAL CONTEXT (use as reference):
{rag_context}

Respond ONLY with a valid JSON array. No explanations, no markdown, just raw JSON:
[
  {{
    "title": "...",
    "content": "...",
    "importance": "HIGH|MEDIUM|LOW"
  }}
]
"""


def run_clause_agent(document_text: str, rag_context: str = "") -> list:
    """
    Detects and extracts key clauses from a legal document.
    Returns a list of clause dicts.
    """
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.1,
        groq_api_key=os.getenv("GROQ_API_KEY"),
    )

    prompt = ChatPromptTemplate.from_template(CLAUSE_DETECTION_PROMPT)
    chain = prompt | llm | StrOutputParser()

    # Truncate document if too long (Groq context window)
    truncated_doc = document_text[:6000] if len(document_text) > 6000 else document_text

    result = chain.invoke({
        "document_text": truncated_doc,
        "rag_context": rag_context[:1500] if rag_context else "No additional context available.",
    })

    # Parse JSON safely
    try:
        # Strip any accidental markdown code fences
        clean = result.strip().strip("```json").strip("```").strip()
        clauses = json.loads(clean)
        return clauses if isinstance(clauses, list) else []
    except Exception as e:
        print(f"[ClauseAgent] JSON parse error: {e}\nRaw output: {result[:300]}")
        return [{"title": "General Clauses", "content": result[:300], "importance": "MEDIUM"}]
