# app.py
import streamlit as st
import httpx

st.set_page_config(page_title="Local RAG Portal", page_icon="⚡", layout="centered")

st.title("⚡ Local-First Enterprise RAG Engine")
st.caption("Production Architecture Showcase: FastAPI | Containerized pgvector | Asynchronous Ollama")

st.write("---")

# Section 1: Knowledge Block Ingestion Interface
st.subheader("Ingest Knowledge Base Document")
doc_text = st.text_area("Insert raw text content for vector processing:", placeholder="Type or paste operational details the AI needs to retain...")

if st.button("Vectorize & Commit Document"):
    if doc_text.strip():
        try:
            # Reaches out directly to the container API layer running on port 8000
            res = httpx.post("http://localhost:8000/documents/ingest", json={"content": doc_text, "metadata": {}})
            if res.status_code == 200:
                st.success("Success: Document converted to a 384-dimensional vector and committed to pgvector!")
            else:
                st.error(f"API Rejected payload: {res.text}")
        except Exception as e:
            st.error(f"Could not connect to FastAPI Backend Container. Details: {e}")
    else:
        st.warning("Cannot ingest an empty text box.")

st.write("---")

# Section 2: Semantic Retrieval Interface
st.subheader("🔍 Ask the System Knowledge Base")
query_input = st.text_input("Enter your inquiry:", placeholder="e.g., What does connection pooling save?")

if st.button("Execute Vector Search Pipeline"):
    if query_input.strip():
        with st.spinner("Executing semantic vector match and generation queries..."):
            try:
                res = httpx.get(f"http://localhost:8000/rag/query?q={query_input}", timeout=30.0)
                if res.status_code == 200:
                    data = res.json()
                    
                    st.markdown("### 🤖 Grounded Generation Response")
                    st.info(data.get("response"))
                    
                    st.markdown("### 📚 Extracted Context Blocks (Top Matches)")
                    st.code(data.get("context"), language="text")
                else:
                    st.error(f"Backend returned an error state: {res.text}")
            except Exception as e:
                st.error(f"Failed to communicate with RAG engine backend container: {e}")