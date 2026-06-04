"""
FastAPI Main Application — AI Legal Document Analyzer API
Endpoints: POST /analyze/text | POST /analyze/file | GET /health
"""
import os
import sys
import io
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

from agents.orchestrator import run_full_analysis
from rag.vectorstore import get_vectorstore

# ── App setup ───────────────────────────────────────────────────
app = FastAPI(
    title="AI Legal Document Analyzer",
    description="Multi-agent LangChain system for legal contract analysis using Groq + RAG",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Models ───────────────────────────────────────────────────────
class TextAnalysisRequest(BaseModel):
    text: str


# ── Startup: pre-load vector store ───────────────────────────────
@app.on_event("startup")
async def startup_event():
    print("[Startup] Pre-loading ChromaDB vector store...")
    try:
        get_vectorstore()
        print("[Startup] Vector store ready.")
    except Exception as e:
        print(f"[Startup] Warning: Vector store failed to load: {e}")


# ── Routes ───────────────────────────────────────────────────────
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "AI Legal Document Analyzer", "version": "1.0.0"}


@app.post("/analyze/text")
async def analyze_text(request: TextAnalysisRequest):
    """Analyze raw text content of a legal document."""
    if not request.text or len(request.text.strip()) < 50:
        raise HTTPException(status_code=400, detail="Document text is too short. Please provide at least 50 characters.")

    try:
        result = run_full_analysis(request.text)
        return JSONResponse(content=result)
    except Exception as e:
        print(f"[API] Analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/analyze/file")
async def analyze_file(file: UploadFile = File(...)):
    """Analyze an uploaded PDF or TXT legal document."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded.")

    filename = file.filename.lower()
    content = await file.read()

    # Extract text based on file type
    document_text = ""

    if filename.endswith(".txt"):
        try:
            document_text = content.decode("utf-8")
        except Exception:
            document_text = content.decode("latin-1")

    elif filename.endswith(".pdf"):
        try:
            import pdfplumber
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                pages_text = []
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        pages_text.append(text)
                document_text = "\n\n".join(pages_text)
        except Exception as e:
            raise HTTPException(status_code=422, detail=f"Failed to parse PDF: {str(e)}")

    elif filename.endswith(".docx"):
        try:
            from docx import Document as DocxDocument
            doc = DocxDocument(io.BytesIO(content))
            document_text = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
        except Exception as e:
            raise HTTPException(status_code=422, detail=f"Failed to parse DOCX: {str(e)}")

    else:
        raise HTTPException(status_code=415, detail="Unsupported file type. Please upload PDF, DOCX, or TXT.")

    if not document_text or len(document_text.strip()) < 50:
        raise HTTPException(status_code=422, detail="Could not extract meaningful text from the document.")

    try:
        result = run_full_analysis(document_text)
        return JSONResponse(content=result)
    except Exception as e:
        print(f"[API] Analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
