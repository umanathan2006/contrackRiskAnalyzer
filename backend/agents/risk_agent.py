"""
Risk Analysis Agent — Scores and categorizes legal risks in a contract.
Uses LangChain with Groq LLM (Llama 3.1).
"""
import os
import json
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

RISK_ANALYSIS_PROMPT = """You are a senior legal risk analyst with 20+ years of experience reviewing contracts.

Analyze the following legal document and identify ALL potential risks.

For each risk, provide:
- category: Type of risk (e.g., "Financial Risk", "IP Risk", "Privacy Risk", "Termination Risk", "Liability Risk", "Compliance Risk")
- description: Clear explanation of the risk and why it matters
- severity: "HIGH", "MEDIUM", or "LOW"

Also compute an overall risk_score from 0-100 where:
- 0-30: LOW risk (standard, fair contract)
- 31-60: MEDIUM risk (some concerning clauses)
- 61-80: HIGH risk (several problematic clauses)
- 81-100: CRITICAL risk (severely one-sided or dangerous)

DOCUMENT:
{document_text}

RAG LEGAL CONTEXT:
{rag_context}

Respond ONLY with valid JSON (no markdown, no explanation):
{{
  "risk_score": <integer 0-100>,
  "risks": [
    {{
      "category": "...",
      "description": "...",
      "severity": "HIGH|MEDIUM|LOW"
    }}
  ]
}}
"""


def run_risk_agent(document_text: str, rag_context: str = "") -> dict:
    """
    Analyzes legal risks in a document.
    Returns dict with risk_score and list of risk items.
    """
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.1,
        groq_api_key=os.getenv("GROQ_API_KEY"),
    )

    prompt = ChatPromptTemplate.from_template(RISK_ANALYSIS_PROMPT)
    chain = prompt | llm | StrOutputParser()

    truncated_doc = document_text[:6000] if len(document_text) > 6000 else document_text

    result = chain.invoke({
        "document_text": truncated_doc,
        "rag_context": rag_context[:1500] if rag_context else "No additional context available.",
    })

    try:
        clean = result.strip().strip("```json").strip("```").strip()
        data = json.loads(clean)
        score = int(data.get("risk_score", 50))
        risks = data.get("risks", [])

        # Determine risk level label
        if score <= 30:
            risk_level = "LOW"
        elif score <= 60:
            risk_level = "MEDIUM"
        elif score <= 80:
            risk_level = "HIGH"
        else:
            risk_level = "CRITICAL"

        return {"risk_score": score, "risk_level": risk_level, "risks": risks}
    except Exception as e:
        print(f"[RiskAgent] JSON parse error: {e}\nRaw: {result[:300]}")
        return {
            "risk_score": 50,
            "risk_level": "MEDIUM",
            "risks": [{"category": "General Risk", "description": "Unable to fully parse risk analysis.", "severity": "MEDIUM"}],
        }
