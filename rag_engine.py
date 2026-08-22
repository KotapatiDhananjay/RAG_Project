"""
rag_engine.py
=============
This file is the "brain" of our project. It does 4 jobs:

  1. Read text out of an uploaded document (PDF or TXT)
  2. Cut that text into small chunks ("pages")
  3. Turn chunks into fingerprints (embeddings) and store them
  4. When a question comes in: find the best matching chunks,
     then ask Google's Gemini AI to answer USING ONLY those chunks.

Think of this file as the librarian robot's brain.
"""

import os
import json
import numpy as np
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader
import google.generativeai as genai
from dotenv import load_dotenv

# Load the secret API key from the .env file
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# -----------------------------------------------------------------
# STEP 0: Set up our tools
# -----------------------------------------------------------------

# This is the "fingerprint maker". It turns text into a list of numbers.
# It runs locally on your computer - no internet needed, and it's free.
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

VECTOR_STORE_DIR = "vector_store"
CHUNKS_PATH = os.path.join(VECTOR_STORE_DIR, "chunks.json")
EMBEDDINGS_PATH = os.path.join(VECTOR_STORE_DIR, "embeddings.npy")

# Gemini is our "smart assistant" that writes the final answer.
gemini_model = genai.GenerativeModel("gemini-3.6-flash")


# -----------------------------------------------------------------
# STEP 1: Read text out of the uploaded file
# -----------------------------------------------------------------
def extract_text(file_path: str) -> str:
    """Pulls raw text out of a PDF or TXT file."""
    if file_path.lower().endswith(".pdf"):
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text() or ""
            text += page_text + "\n"
        return text
    else:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()


# -----------------------------------------------------------------
# STEP 2: Cut the text into small chunks ("pages")
# -----------------------------------------------------------------
def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> list[str]:
    """Splits a big wall of text into smaller overlapping chunks."""
    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk.strip())
        start += chunk_size - overlap

    return [c for c in chunks if c]


# -----------------------------------------------------------------
# STEP 3: Store chunks in the filing cabinet (plain files on disk)
# -----------------------------------------------------------------
def build_knowledge_base(file_path: str) -> int:
    """Reads the document, chunks it, fingerprints each chunk, and saves it."""
    os.makedirs(VECTOR_STORE_DIR, exist_ok=True)

    text = extract_text(file_path)
    chunks = chunk_text(text)

    if not chunks:
        return 0

    embeddings = embedding_model.encode(chunks)

    with open(CHUNKS_PATH, "w", encoding="utf-8") as f:
        json.dump(chunks, f)

    np.save(EMBEDDINGS_PATH, embeddings)

    return len(chunks)


# -----------------------------------------------------------------
# STEP 4: Answer a question using ONLY the document
# -----------------------------------------------------------------
def _cosine_similarity(query_vec: np.ndarray, all_vecs: np.ndarray) -> np.ndarray:
    """Measures how 'close in meaning' the question is to every chunk."""
    query_norm = query_vec / np.linalg.norm(query_vec)
    chunk_norms = all_vecs / np.linalg.norm(all_vecs, axis=1, keepdims=True)
    return chunk_norms @ query_norm


def ask_question(question: str, top_k: int = 4) -> dict:
    """
    1. Fingerprint the question
    2. Find the top_k most similar chunks in the filing cabinet
    3. Hand those chunks + the question to Gemini
    4. Tell Gemini: "Only use this text. If it's not in here, say so."
    """
    if not os.path.exists(CHUNKS_PATH) or not os.path.exists(EMBEDDINGS_PATH):
        return {
            "answer": "I don't have a document loaded yet, so I can't answer that.",
            "sources": [],
        }

    with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    all_embeddings = np.load(EMBEDDINGS_PATH)

    question_embedding = embedding_model.encode([question])[0]
    scores = _cosine_similarity(question_embedding, all_embeddings)

    top_indices = np.argsort(scores)[::-1][:top_k]
    retrieved_chunks = [chunks[i] for i in top_indices]

    if not retrieved_chunks:
        return {
            "answer": "I don't have a document loaded yet, so I can't answer that.",
            "sources": [],
        }

    context = "\n\n---\n\n".join(retrieved_chunks)

    prompt = (
        "You are a helpful assistant that answers questions using ONLY the "
        "context provided below. Do not use any outside knowledge or "
        "information from the internet. If the answer cannot be found in "
        "the context, say clearly: 'I cannot find that in the document.' "
        "Do not make anything up.\n\n"
        f"CONTEXT:\n{context}\n\nQUESTION:\n{question}"
    )

    response = gemini_model.generate_content(prompt)
    answer = response.text

    return {"answer": answer, "sources": retrieved_chunks}