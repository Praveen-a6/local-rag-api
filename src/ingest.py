# src/ingest.py
from pydantic import BaseModel, Field
from sentence_transformers import SentenceTransformer
import json

# Reuses the exact model you just downloaded
encoder = SentenceTransformer("all-MiniLM-L6-v2")

class DocumentPayload(BaseModel):
    content: str = Field(..., min_length=3)
    metadata: dict = Field(default_factory=dict)

async def init_vector_db(conn):
    """Ensures pgvector extension and sample tables are ready."""
    await conn.execute("CREATE EXTENSION IF NOT EXISTS vector;")
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS sample_knowledge (
            id SERIAL PRIMARY KEY,
            content TEXT NOT NULL,
            metadata JSONB,
            embedding vector(384)
        );
    """)

async def store_document(conn, doc: DocumentPayload):
    """Vectorizes text and inserts it into pgvector."""
    vector = encoder.encode(doc.content).tolist()
    vector_str = str(vector)
    
    await conn.execute(
        """
        INSERT INTO sample_knowledge (content, metadata, embedding)
        VALUES ($1, $2, $3::vector)
        """,
        doc.content, json.dumps(doc.metadata), vector_str
    )