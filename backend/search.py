import os
from dotenv import load_dotenv
from embeddings import embed_texts
from db import supabase

load_dotenv()

MIN_SIMILARITY = float(os.getenv("MIN_SIMILARITY", "0.45"))


def rrf_merge(vector_rows, keyword_rows, k=60, top_n=5):
    """Reciprocal Rank Fusion: combine two ranked lists into one."""
    scores, rows = {}, {}
    for rank, row in enumerate(vector_rows, start=1):
        scores[row["id"]] = scores.get(row["id"], 0) + 1 / (k + rank)
        rows[row["id"]] = row
    for rank, row in enumerate(keyword_rows, start=1):
        scores[row["id"]] = scores.get(row["id"], 0) + 1 / (k + rank)
        rows.setdefault(row["id"], row)
    best = sorted(scores, key=scores.get, reverse=True)[:top_n]
    return [{**rows[i], "score": round(scores[i], 4)} for i in best]


def hybrid_search(question: str, client_name: str, top_n: int = 5) -> list[dict]:
    query_vec = embed_texts([question], task_type="RETRIEVAL_QUERY")[0]

    vector_rows = (
        supabase.rpc(
            "match_chunks",
            {"query_embedding": query_vec, "match_client": client_name, "match_count": 10},
        )
        .execute()
        .data
    )
    keyword_rows = (
        supabase.rpc(
            "keyword_chunks",
            {"query_text": question, "match_client": client_name, "match_count": 10},
        )
        .execute()
        .data
    )

    # Drop weak vector matches so unrelated questions return nothing
    vector_rows = [r for r in vector_rows if r["similarity"] >= MIN_SIMILARITY]

    return rrf_merge(vector_rows, keyword_rows, top_n=top_n)