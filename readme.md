DocMind — Document-based RAG Question Answering System
Overview

DocMind is a Python-based RAG application that allows users to upload PDF or TXT documents and ask questions about their content.

The system retrieves relevant information from the uploaded document and uses Google Gemini to generate answers based on the retrieved context.

Features
Upload PDF and TXT documents.
Extract text from uploaded documents.
Split documents into smaller overlapping chunks.
Generate embeddings using Sentence Transformers.
Store document chunks and embeddings locally.
Perform cosine similarity search.
Retrieve the most relevant document sections.
Generate answers using Google Gemini.
Provides document-based answers instead of relying on general AI knowledge.
Simple web interface using Streamlit.
Supports local document processing.
How It Works

The project uses a Retrieval-Augmented Generation (RAG) pipeline.

Document Upload
       ↓
Text Extraction
       ↓
Text Chunking
       ↓
Embedding Generation
       ↓
Vector Store
       ↓
Question
       ↓
Question Embedding
       ↓
Similarity Search
       ↓
Relevant Chunks
       ↓
Gemini API
       ↓
Answer
Document Processing
The user uploads a PDF or TXT file.
pypdf extracts the text from the document.
The text is divided into approximately 800-character overlapping chunks.
Sentence Transformers generates embeddings for each chunk.
The chunks and embeddings are stored in the local vector store.
Question Answering
The user enters a question.
The question is converted into an embedding.
Cosine similarity is used to find relevant document chunks.
The most relevant chunks are added to the prompt.
Google Gemini generates an answer using the retrieved context.
If the information cannot be found in the document, the system is instructed to respond accordingly.
Technologies Used
Component	Technology
Programming Language	Python
Web Interface	Streamlit
Text Extraction	pypdf
Embeddings	Sentence Transformers
Embedding Model	all-MiniLM-L6-v2
Similarity Search	NumPy
AI Model	Google Gemini API
Environment Variables	python-dotenv
Project Structure
RAG Project/
├── app.py
├── rag_engine.py
├── requirements.txt
├── .env
├── uploaded_docs/
└── vector_store/
    ├── chunks.json
    └── embeddings.npy
Requirements
Python 3.x
Modern web browser
Google Gemini API key

No separate database or vector database server is required.

Setup
1. Create a Virtual Environment
python -m venv venv

Activate the environment on Windows:

venv\Scripts\activate
2. Install Dependencies
pip install -r requirements.txt
3. Configure the API Key

Create a .env file in the project directory:

GOOGLE_API_KEY=your_key_here

Add your Google Gemini API key as the value.

Do not upload the .env file to GitHub.

4. Run the Application
streamlit run app.py

The application will open in your web browser.

Usage
Start the Streamlit application.
Upload a PDF or TXT document.
Wait for the document to finish processing.
Enter a question related to the uploaded document.
Submit the question.
View the generated answer.

When a new document is uploaded, the previous document processing and chat history are replaced.

Local Processing

The following operations are performed locally:

Document text extraction
Text chunking
Embedding generation
Vector storage
Similarity search

The question and relevant document chunks are sent to the Google Gemini API only for generating the final answer.

Notes

If you receive a 404 model not found error from Gemini, the model name being used may no longer be available. Check the currently supported Gemini model and update the model configuration in rag_engine.py.

To update the requirements file with the packages installed in your environment:

pip freeze > requirements.txt
GitHub Setup

Make sure your .gitignore contains:

venv/
.venv/
.env
__pycache__/
*.pyc
.idea/
vector_store/
uploaded_docs/

This prevents your virtual environment, API key, and generated files from being uploaded to GitHub.

Concepts Covered
Retrieval-Augmented Generation
Natural Language Processing
Text Embeddings
Semantic Search
Vector Similarity
Document Processing
Prompt Construction
Generative AI
Streamlit
Environment Variables
Future Enhancements
Support multiple documents at the same time.
Add document source citations.
Add page-level references.
Add conversation history.
Support additional document formats.
Add document summarization.
Improve the retrieval algorithm.
Add user authentication.
Add a more advanced chat interface.
Disclaimer

This project is developed for educational purposes. The generated answers depend on the quality of the uploaded document, retrieval process, and AI model response.

Author

Kotapati Dhananjay

GitHub: https://github.com/KotapatiDhananjay
