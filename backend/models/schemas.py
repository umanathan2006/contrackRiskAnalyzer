"""
Pydantic schemas for request/response models.
"""
from pydantic import BaseModel
from typing import List, Optional


class AnalysisRequest(BaseModel):
    text: str


class Clause(BaseModel):
    title: str
    content: str
    importance: str  # "HIGH" | "MEDIUM" | "LOW"


class RiskItem(BaseModel):
    category: str
    description: str
    severity: str  # "HIGH" | "MEDIUM" | "LOW"


class AnalysisResponse(BaseModel):
    risk_score: int                    # 0-100
    risk_level: str                    # "LOW" | "MEDIUM" | "HIGH" | "CRITICAL"
    clauses: List[Clause]
    risks: List[RiskItem]
    simplified_explanation: str
    key_obligations: List[str]
    recommendations: List[str]
    rag_context: Optional[str] = None
