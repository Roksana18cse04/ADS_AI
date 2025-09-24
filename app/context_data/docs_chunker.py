# docs_chunker.py
import os
import json
import google.generativeai as genai
from app.config import GEMINI_API_KEY

# Configure Gemini API key
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100):
    """
    Split long text into overlapping chunks.
    """
    chunks = []
    i = 0
    while i < len(text):
        chunk = text[i:i + chunk_size]
        chunks.append(chunk.strip())
        i += chunk_size - overlap
    return chunks


def load_docs(file_path: str) -> str:
    """
    Load docs/blueprint text from a file with flexible encoding handling.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Docs file not found: {file_path}")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except UnicodeDecodeError:
        # fallback to latin-1 (ISO-8859-1)
        with open(file_path, "r", encoding="latin-1", errors="ignore") as f:
            return f.read()


def get_embeddings(chunks):
    """
    Generate embeddings for all text chunks using Gemini API.
    """
    model = "gemini-embedding-001"   # correct Gemini embedding model
    results = []

    for idx, chunk in enumerate(chunks):
        if not chunk.strip():
            continue

        resp = genai.embed_content(
            model=model,
            content=chunk,
            task_type="retrieval_document"  # optimized for RAG use-case
        )

        # Gemini returns a list of embeddings
        embedding = resp["embedding"] if "embedding" in resp else resp["embeddings"][0]

        results.append({
            "id": idx,
            "text": chunk,
            "vector": embedding  # keep same key as your RAG code expects
        })
        print(f"[INFO] Embedded chunk {idx+1}/{len(chunks)}")

    return results


def save_embeddings(data, output_path: str):
    """
    Save embeddings into a JSON file.
    """
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"[INFO] Saved {len(data)} embeddings to {output_path}")


if __name__ == "__main__":
    input_file = r"app/context_data/Adelo Blueprint.pdf"  # ensure PDF is converted to text
    output_file = "docs_embeddings.json"

    print("[INFO] Loading docs...")
    docs_text = load_docs(input_file)

    print("[INFO] Splitting into chunks...")
    
    chunks = chunk_text(docs_text, chunk_size=800, overlap=100)
    print(f"[INFO] Created {len(chunks)} chunks")

    print("[INFO] Generating embeddings with Gemini...")
    embedded_data = get_embeddings(chunks)

    print("[INFO] Saving embeddings...")
    save_embeddings(embedded_data, output_file)

    print("[DONE] Chunking + Embedding completed 🚀")
