import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from fastapi import UploadFile, File
from ingest import build_chunks

load_dotenv()

app = FastAPI(title="AgencyBrain API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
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
async def upload(file: UploadFile = File(...)):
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

    return {
        "filename": file.filename,
        "total_chunks": len(chunks),
        "preview": chunks[:3],
    }