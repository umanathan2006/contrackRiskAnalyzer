"""
Legal Explanation Agent — Simplifies legal language into plain English.
Also extracts key obligations and actionable recommendations.
"""
import os
import json
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

EXPLANATION_PROMPT = """You are a legal expert who specializes in explaining complex legal documents to everyday people.

Your task is to:
1. Write a simplified_explanation: A clear, plain-English summary of the entire document (3-5 sentences). Use simple language a non-lawyer can understand.
2. List key_obligations: What the person signing MUST do (max 6 bullet points, short and clear)
3. List recommendations: Practical advice on what to negotiate, question, or be careful about (max 5 bullet points)

DOCUMENT:
{document_text}

RAG LEGAL CONTEXT:
{rag_context}

Respond ONLY with valid JSON (no markdown, no explanation):
{{
  "simplified_explanation": "...",
  "key_obligations": [
    "...",
    "..."
  ],
  "recommendations": [
    "...",
    "..."
  ]
}}
"""


def run_explanation_agent(document_text: str, rag_context: str = "") -> dict:
    """
    Generates plain-English explanation, obligations, and recommendations.
    """
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.3,
        groq_api_key=os.getenv("GROQ_API_KEY"),
    )

    prompt = ChatPromptTemplate.from_template(EXPLANATION_PROMPT)
    chain = prompt | llm | StrOutputParser()

    truncated_doc = document_text[:6000] if len(document_text) > 6000 else document_text

    result = chain.invoke({
        "document_text": truncated_doc,
        "rag_context": rag_context[:1500] if rag_context else "No additional context available.",
    })

    try:
        clean = result.strip().strip("```json").strip("```").strip()
        data = json.loads(clean)
        return {
            "simplified_explanation": data.get("simplified_explanation", "Unable to generate explanation."),
            "key_obligations": data.get("key_obligations", []),
            "recommendations": data.get("recommendations", []),
        }
    except Exception as e:
        print(f"[ExplanationAgent] JSON parse error: {e}\nRaw: {result[:300]}")
        return {
            "simplified_explanation": result[:500],
            "key_obligations": [],
            "recommendations": [],
        }
