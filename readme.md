# DocMind — Document-based RAG Question Answering System

Upload a PDF or TXT file and ask questions about it. Answers come **only**
from the content of that document — never from the internet or the AI's
general knowledge.

## How it works

This is a RAG (Retrieval-Augmented Generation) project. It runs in two phases:

**Phase 1 — Ingestion (runs once, when you upload a file)**
1. **Upload document** — PDF or TXT file, saved to `uploaded_docs/`
2. **Extract text** — `pypdf` reads the raw text out of the file
3. **Split into chunks** — text is cut into ~800-character overlapping pieces
4. **Create embeddings** — `sentence-transformers` (MiniLM model) turns each
   chunk into a vector of numbers that captures its meaning
5. **Save to vector store** — chunks and their vectors are saved to
   `vector_store/chunks.json` and `vector_store/embeddings.npy`

**Phase 2 — Query (runs every time you ask a question)**
1. **Type a question** — in the chat box
2. **Embed the question** — using the same MiniLM model as the chunks
3. **Find similar chunks** — cosine similarity search against the vector store
4. **Build a prompt** — the question + only the top matching chunks
5. **Gemini generates the answer** — grounded strictly in that context, with
   instructions to say "I cannot find that in the document" if the answer
   isn't there

Everything in Phase 1 and steps 1–3 of Phase 2 runs **locally on your
computer**, for free, with no internet required. Only the final step sends
your question and the matched chunks to Google's Gemini API to generate the
answer text.

## Project structure

```
RAG Project/
├── app.py              # Streamlit UI — the screen you interact with
├── rag_engine.py        # The "brain" — ingestion + retrieval + generation
├── requirements.txt      # List of Python packages this project needs
├── .env                 # Your private Gemini API key (not shared/committed)
├── uploaded_docs/        # Uploaded files get saved here
└── vector_store/         # Saved chunks + embeddings live here
    ├── chunks.json
    └── embeddings.npy
```

## Setup

1. **Create and activate a virtual environment**
   ```
   python -m venv venv
   venv\Scripts\activate        # Windows
   ```

2. **Install the required packages**
   ```
   pip install -r requirements.txt
   ```

3. **Get a free Gemini API key**
   - Go to [aistudio.google.com](https://aistudio.google.com), sign in, click
     **Get API key** → **Create API key**
   - No credit card required for the free tier

4. **Create a `.env` file** in the project folder with:
   ```
   GOOGLE_API_KEY=your_key_here
   ```

5. **Run the app**
   ```
   streamlit run app.py
   ```
   This opens the app in your browser automatically.

## Tech stack

| Purpose | Tool |
|---|---|
| Web interface | Streamlit |
| Text extraction | pypdf |
| Embeddings (local, free) | sentence-transformers (all-MiniLM-L6-v2) |
| Similarity search | numpy (cosine similarity) |
| Answer generation | Google Gemini API (gemini-3.6-flash) |
| Config / secrets | python-dotenv |

## Notes

- If you see a `404 model not found` error from Gemini, Google has likely
  retired the model name in use — check
  [ai.google.dev/gemini-api/docs/models](https://ai.google.dev/gemini-api/docs/models)
  for the current model ID and update the `genai.GenerativeModel(...)` line
  in `rag_engine.py`.
- Uploading a new document clears the previous chat history and rebuilds the
  vector store from scratch — one document is "active" at a time.
- To freeze your exact working setup for future reuse, run:
  ```
  pip freeze > requirements.txt
  ```