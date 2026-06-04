"""
Orchestrator — Coordinates all 4 agents to produce a complete legal analysis.
Pipeline: Document Retrieval → Clause Detection → Risk Analysis → Legal Explanation
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.retrieval_agent import run_retrieval_agent
from agents.clause_agent import run_clause_agent
from agents.risk_agent import run_risk_agent
from agents.explanation_agent import run_explanation_agent


def run_full_analysis(document_text: str) -> dict:
    """
    Master orchestrator that runs all 4 agents in sequence and
    returns a unified analysis result.
    """
    print("\n" + "="*60)
    print("  AI LEGAL DOCUMENT ANALYZER -- MULTI-AGENT PIPELINE")
    print("="*60)

    # -- STEP 1: Document Retrieval Agent (RAG) ------------------
    print("\n[Step 1/4] Document Retrieval Agent -> Fetching RAG context...")
    try:
        rag_context = run_retrieval_agent(document_text)
        print(f"  [OK] Retrieved {len(rag_context)} chars of legal context")
    except Exception as e:
        print(f"  [ERROR] Retrieval failed: {e}")
        rag_context = ""

    # -- STEP 2: Clause Detection Agent -------------------------
    print("\n[Step 2/4] Clause Detection Agent -> Extracting clauses...")
    try:
        clauses = run_clause_agent(document_text, rag_context)
        print(f"  [OK] Detected {len(clauses)} clauses")
    except Exception as e:
        print(f"  [ERROR] Clause detection failed: {e}")
        clauses = []

    # -- STEP 3: Risk Analysis Agent -----------------------------
    print("\n[Step 3/4] Risk Analysis Agent -> Scoring risks...")
    try:
        risk_data = run_risk_agent(document_text, rag_context)
        print(f"  [OK] Risk Score: {risk_data['risk_score']}/100 ({risk_data['risk_level']})")
    except Exception as e:
        print(f"  [ERROR] Risk analysis failed: {e}")
        risk_data = {"risk_score": 50, "risk_level": "MEDIUM", "risks": []}

    # -- STEP 4: Legal Explanation Agent -------------------------
    print("\n[Step 4/4] Legal Explanation Agent -> Generating plain-English explanation...")
    try:
        explanation_data = run_explanation_agent(document_text, rag_context)
        print("  [OK] Explanation generated")
    except Exception as e:
        print(f"  [ERROR] Explanation failed: {e}")
        explanation_data = {
            "simplified_explanation": "Unable to generate explanation.",
            "key_obligations": [],
            "recommendations": [],
        }

    print("\n" + "="*60)
    print("  ANALYSIS COMPLETE")
    print("="*60 + "\n")

    return {
        "risk_score": risk_data["risk_score"],
        "risk_level": risk_data["risk_level"],
        "clauses": clauses,
        "risks": risk_data["risks"],
        "simplified_explanation": explanation_data["simplified_explanation"],
        "key_obligations": explanation_data["key_obligations"],
        "recommendations": explanation_data["recommendations"],
        "rag_context": rag_context[:800] if rag_context else None,
    }
