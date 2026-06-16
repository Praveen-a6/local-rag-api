# src/main.py
from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
import httpx
from src.config import settings
from src.database import db
from src.ingest import DocumentPayload, store_document, encoder, init_vector_db

http_client = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global http_client
    await db.connect()
    
    async with db.pool.acquire() as conn:
        await init_vector_db(conn)
        
    http_client = httpx.AsyncClient(base_url="http://host.docker.internal:11434", timeout=30.0)
    yield
    await http_client.aclose()
    await db.disconnect()

app = FastAPI(title="Decoupled Enterprise RAG API", lifespan=lifespan)

@app.post("/documents/ingest")
async def ingest_document(payload: DocumentPayload):
    async with db.pool.acquire() as conn:
        await store_document(conn, payload)
        return {"status": "success", "message": "Document securely vectorized and stored."}

@app.get("/rag/query")
async def query_rag(q: str):
    if not db.pool or not http_client:
        raise HTTPException(status_code=500, detail="Core systems uninitialized.")
        
    query_vector = str(encoder.encode(q).tolist())
    
    async with db.pool.acquire() as conn:
        # Querying our verified sample_knowledge table
        rows = await conn.fetch(
            """
            SELECT content FROM sample_knowledge 
            ORDER BY embedding <=> $1::vector 
            LIMIT 2;
            """,
            query_vector
        )
    
    if not rows:
        return {"query": q, "context": "No matches found.", "response": "I lack context to answer."}
        
    context = "\n".join([r['content'] for r in rows])
    prompt = f"Context:\n{context}\n\nQuestion: {q}\nAnswer concisely based ONLY on context provided:"
    
    try:
        response = await http_client.post("/api/generate", json={
            "model": "qwen2.5:0.5b",
            "prompt": prompt,
            "stream": False
        })
        response.raise_for_status()
        llm_output = response.json().get("response", "").strip()
    except Exception as e:
        llm_output = f"[Ollama Engine Offline. Vector Context Retrieved: {context}]"
    
    return {
        "query": q,
        "context": context,
        "response": llm_output
    }