import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))


def save_document(client_name: str, title: str, doc_type: str) -> str:
    """Insert a document row and return its id."""
    res = (
        supabase.table("documents")
        .insert({"client_name": client_name, "title": title, "doc_type": doc_type})
        .execute()
    )
    return res.data[0]["id"]


def save_chunks(document_id: str, client_name: str, chunks: list[dict], vectors: list[list[float]]):
    """Insert chunks with their embeddings, in batches."""
    rows = [
        {
            "document_id": document_id,
            "client_name": client_name,
            "page": c["page"],
            "chunk_index": c["chunk_index"],
            "content": c["content"],
            "embedding": v,
        }
        for c, v in zip(chunks, vectors)
    ]
    for i in range(0, len(rows), 50):
        supabase.table("chunks").insert(rows[i : i + 50]).execute()


def delete_document(document_id: str):
    """Remove a document (its chunks are deleted automatically)."""
    supabase.table("documents").delete().eq("id", document_id).execute()