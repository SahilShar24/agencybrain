import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001")
DIMENSIONS = 768


def embed_texts(texts: list[str], task_type: str = "RETRIEVAL_DOCUMENT") -> list[list[float]]:
    """Turn a list of texts into a list of 768-number vectors."""
    vectors = []
    for i in range(0, len(texts), 50):
        batch = texts[i : i + 50]
        res = client.models.embed_content(
            model=EMBED_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=DIMENSIONS,
            ),
        )
        vectors.extend(e.values for e in res.embeddings)
    return vectors