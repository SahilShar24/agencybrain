import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from fastapi import UploadFile, File, Form
from ingest import build_chunks
from embeddings import embed_texts
from db import save_document, save_chunks, delete_document, supabase
from rag import answer_question
from scope import check_scope

load_dotenv()
ALLOW_UPLOADS = os.getenv("ALLOW_UPLOADS", "true").lower() == "true"
app = FastAPI(title="AgencyBrain API")

origins = [
    o.strip()
    for o in os.getenv(
        "ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
    ).split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = (
    "You are an assistant for a digital agency's account managers. "
    "Answer clearly and concisely. If you are not sure, say so."
)


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str


@app.get("/")
def health_check():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=req.question,
            config={"system_instruction": SYSTEM_PROMPT},
        )
        return ChatResponse(answer=response.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM error: {e}")
    
@app.post("/upload")
async def upload(
    file: UploadFile = File(...),
    client_name: str = Form(...),
    doc_type: str = Form("other"),
):
    if not ALLOW_UPLOADS:
        raise HTTPException(
            status_code=403,
            detail="Uploads are disabled in this public demo.",
        )

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="File is empty")

    try:
        chunks = build_chunks(file.filename, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not read file: {e}")

    if not chunks:
        raise HTTPException(
            status_code=422,
            detail="No text found. The file may be a scanned image.",
            
        )

    document_id = None
    try:
        vectors = embed_texts([c["content"] for c in chunks])
        document_id = save_document(client_name, file.filename, doc_type)
        save_chunks(document_id, client_name, chunks, vectors)
    except Exception as e:
        if document_id:
            delete_document(document_id)  # avoid half-saved documents
        raise HTTPException(status_code=500, detail=f"Could not index file: {e}")

    return {
        "document_id": document_id,
        "filename": file.filename,
        "client_name": client_name,
        "total_chunks": len(chunks),
    }

class AskRequest(BaseModel):
    question: str
    client_name: str


@app.post("/ask")
def ask(req: AskRequest):
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    try:
        return answer_question(req.question, req.client_name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {e}")

@app.get("/clients")
def list_clients():
    rows = supabase.table("documents").select("client_name").execute().data
    return {"clients": sorted({r["client_name"] for r in rows})}

class ScopeRequest(BaseModel):
    request_text: str
    client_name: str


@app.post("/scope-check")
def scope_check(req: ScopeRequest):
    if not req.request_text.strip():
        raise HTTPException(status_code=400, detail="Request text cannot be empty")
    try:
        return check_scope(req.request_text, req.client_name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scope check error: {e}")