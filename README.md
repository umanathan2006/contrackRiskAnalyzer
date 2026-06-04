# AI Legal Document Analyzer

## Overview
A production-grade multi-agent AI system that analyzes legal contracts. Upload a PDF, DOCX, or paste text — and get instant:
- ✅ **Risk Score** (0–100)
- ✅ **Key Clauses** detected and categorized
- ✅ **Risk Items** with severity levels
- ✅ **Plain-English Explanation** via Legal Explanation Agent
- ✅ **Key Obligations & Recommendations**
- ✅ **RAG Context** from legal knowledge base

---

## Tech Stack
| Component | Technology |
|-----------|------------|
| LLM | Groq Llama 3.1 8B Instant |
| Agents | LangChain AgentExecutor |
| RAG | ChromaDB + HuggingFace all-MiniLM-L6-v2 |
| Backend | FastAPI + Uvicorn |
| PDF Parsing | pdfplumber |
| Frontend | HTML5 + CSS3 + Vanilla JS |

---

## Setup Instructions

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure API Key
Edit `backend/.env`:
```
GROQ_API_KEY=your_groq_api_key_here
```

### 3. Start Backend
```bash
cd backend
uvicorn main:app --reload --port 8000
```

### 4. Open Frontend
Open `frontend/index.html` in your browser (or serve with live server).

---

## Agent Architecture

```
User Document
     │
     ▼
[Orchestrator]
     │
     ├──▶ [1] Document Retrieval Agent  ──▶ ChromaDB RAG
     ├──▶ [2] Clause Detection Agent    ──▶ Extracts key clauses
     ├──▶ [3] Risk Analysis Agent       ──▶ Risk score 0-100
     └──▶ [4] Legal Explanation Agent   ──▶ Plain-English summary
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/analyze/text` | Analyze raw text |
| POST | `/analyze/file` | Upload PDF/DOCX/TXT |

---

## Project Structure
```
AIcontractAnalyzer/
├── backend/
│   ├── main.py                    # FastAPI entry point
│   ├── .env                       # API keys
│   ├── requirements.txt
│   ├── agents/
│   │   ├── orchestrator.py        # Master coordinator
│   │   ├── clause_agent.py        # Clause Detection
│   │   ├── risk_agent.py          # Risk Analysis
│   │   ├── explanation_agent.py   # Legal Explanation
│   │   └── retrieval_agent.py     # RAG Retrieval
│   ├── rag/
│   │   └── vectorstore.py         # ChromaDB setup
│   ├── models/
│   │   └── schemas.py             # Pydantic models
│   └── sample_docs/
│       └── legal_knowledge_base.py
└── frontend/
    ├── index.html
    ├── style.css
    └── app.js
```
