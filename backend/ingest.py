from io import BytesIO
from pypdf import PdfReader
from docx import Document


def extract_pages(filename: str, data: bytes) -> list[dict]:
    """Return a list of {"page": int, "text": str} from a PDF or DOCX file."""
    name = filename.lower()
    pages = []

    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(data))
        for i, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append({"page": i, "text": text})

    elif name.endswith(".docx"):
        doc = Document(BytesIO(data))
        text = "\n".join(p.text for p in doc.paragraphs)
        if text.strip():
            pages.append({"page": 1, "text": text})

    else:
        raise ValueError("Only PDF and DOCX files are supported")

    return pages


def clean_text(text: str) -> str:
    """Collapse extra spaces and line breaks."""
    return " ".join(text.split())


def chunk_text(text: str, size: int = 800, overlap: int = 150) -> list[str]:
    """Split text into overlapping chunks of about `size` characters."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def build_chunks(filename: str, data: bytes) -> list[dict]:
    """Full pipeline: extract, clean, chunk. Keeps the page number per chunk."""
    results = []
    index = 0
    for page in extract_pages(filename, data):
        text = clean_text(page["text"])
        for chunk in chunk_text(text):
            results.append(
                {"chunk_index": index, "page": page["page"], "content": chunk}
            )
            index += 1
    return results