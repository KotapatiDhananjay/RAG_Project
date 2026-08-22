"""
app.py
======
This is the SCREEN the user sees and clicks on.
It doesn't do any "thinking" itself - it just calls functions
from rag_engine.py and shows the results nicely.

Run this with:  streamlit run app.py
"""

import os
import streamlit as st
from rag_engine import build_knowledge_base, ask_question

st.set_page_config(
    page_title="DocMind — Ask Your Document",
    page_icon="🧠",
    layout="wide",
)

# -----------------------------------------------------------------
# 0. CUSTOM STYLING — this is what makes it look "designed" instead
#    of default Streamlit. It's just CSS, injected once at the top.
# -----------------------------------------------------------------
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #0f1117 0%, #171a23 100%);
    }
    .doc-hero {
        padding: 1.6rem 2rem;
        border-radius: 18px;
        background: linear-gradient(120deg, #6C63FF 0%, #4F8CFF 100%);
        margin-bottom: 1.4rem;
        box-shadow: 0 8px 30px rgba(76, 100, 255, 0.25);
    }
    .doc-hero h1 {
        color: white;
        font-size: 1.9rem;
        margin-bottom: 0.2rem;
    }
    .doc-hero p {
        color: rgba(255,255,255,0.85);
        font-size: 0.95rem;
        margin: 0;
    }
    .status-pill {
        display: inline-block;
        padding: 0.25rem 0.8rem;
        border-radius: 999px;
        background: rgba(108, 99, 255, 0.15);
        color: #b7b1ff;
        font-size: 0.8rem;
        font-weight: 600;
        margin-bottom: 0.6rem;
    }
    .source-chunk {
        background: #1c1f2b;
        border-left: 3px solid #6C63FF;
        padding: 0.7rem 1rem;
        border-radius: 8px;
        margin-bottom: 0.6rem;
        font-size: 0.85rem;
        color: #cfd2e0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Make sure the folder for saving uploads exists
os.makedirs("uploaded_docs", exist_ok=True)

# Keep a running chat history so old Q&A pairs don't disappear
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

# -----------------------------------------------------------------
# 1. HERO HEADER
# -----------------------------------------------------------------
st.markdown(
    """
    <div class="doc-hero">
        <h1>🧠 DocMind</h1>
        <p>Upload a document and ask it anything. Answers come only from
        what's inside the file — never the internet.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------
# 2. SIDEBAR — this is where the file upload now lives, so the
#    main screen is dedicated entirely to the conversation.
# -----------------------------------------------------------------
with st.sidebar:
    st.markdown("### 📁 Your document")
    uploaded_file = st.file_uploader("Upload a PDF or TXT file", type=["pdf", "txt"])

    if uploaded_file is not None:
        save_path = os.path.join("uploaded_docs", uploaded_file.name)
        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        if st.session_state.get("last_file") != uploaded_file.name:
            with st.spinner("Reading and understanding your document..."):
                num_chunks = build_knowledge_base(save_path)
            st.session_state["last_file"] = uploaded_file.name
            st.session_state["num_chunks"] = num_chunks
            st.session_state["chat_history"] = []  # fresh doc, fresh chat
            st.success(f"Loaded **{uploaded_file.name}**")

    if "last_file" in st.session_state:
        st.markdown(
            f'<span class="status-pill">📄 {st.session_state["last_file"]} '
            f'· {st.session_state.get("num_chunks", "?")} chunks</span>',
            unsafe_allow_html=True,
        )
        if st.button("🗑️ Clear conversation"):
            st.session_state["chat_history"] = []
            st.rerun()
    else:
        st.info("No document loaded yet.")

    st.markdown("---")
    st.caption("Built with Streamlit + Gemini · Runs locally, answers only from your file.")

# -----------------------------------------------------------------
# 3. MAIN CHAT AREA
# -----------------------------------------------------------------
if "last_file" not in st.session_state:
    st.markdown("### 👋 Get started")
    st.write("Upload a PDF or TXT file from the sidebar to start asking questions.")
else:
    # Replay the past conversation as chat bubbles
    for entry in st.session_state["chat_history"]:
        with st.chat_message("user"):
            st.write(entry["question"])
        with st.chat_message("assistant", avatar="🧠"):
            st.write(entry["answer"])
            if entry["sources"]:
                with st.expander("📚 See the exact text used to answer"):
                    for i, chunk in enumerate(entry["sources"], start=1):
                        st.markdown(
                            f'<div class="source-chunk"><b>Chunk {i}</b><br>{chunk}</div>',
                            unsafe_allow_html=True,
                        )

    # New question input, chat-style, pinned at the bottom
    question = st.chat_input("Ask something about your document...")

    if question:
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant", avatar="🧠"):
            with st.spinner("Searching the document..."):
                result = ask_question(question)
            st.write(result["answer"])
            if result["sources"]:
                with st.expander("📚 See the exact text used to answer"):
                    for i, chunk in enumerate(result["sources"], start=1):
                        st.markdown(
                            f'<div class="source-chunk"><b>Chunk {i}</b><br>{chunk}</div>',
                            unsafe_allow_html=True,
                        )

        st.session_state["chat_history"].append(
            {
                "question": question,
                "answer": result["answer"],
                "sources": result["sources"],
            }
        )