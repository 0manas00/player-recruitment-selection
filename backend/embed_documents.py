"""
ScoutIQ — Document Embedding Ingestion
Reads scouting_documents rows without embeddings,
generates IBM Slate 768-dim embeddings via watsonx.ai,
and stores them back into pgvector.

Usage:
    python embed_documents.py
"""

import os, sys
import psycopg2, psycopg2.extras

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from agents.watsonx_client import get_embedding_model

DB_URL = os.environ["IBM_CLOUD_DB_URL"]
BATCH  = 10  # API batch size


def main():
    print("🔢 ScoutIQ — Embedding Ingestion")
    embed = get_embedding_model()
    conn  = psycopg2.connect(DB_URL, cursor_factory=psycopg2.extras.RealDictCursor)
    cur   = conn.cursor()

    cur.execute(
        "SELECT id, content FROM scouting_documents WHERE embedding IS NULL ORDER BY id"
    )
    rows = cur.fetchall()
    print(f"📄 Found {len(rows)} documents without embeddings")

    for i in range(0, len(rows), BATCH):
        batch = rows[i : i + BATCH]
        texts  = [r["content"][:2000] for r in batch]  # IBM Slate max context
        ids    = [r["id"] for r in batch]

        result  = embed.embed_documents(texts=texts)
        vectors = result["results"]   # list of {"embedding": [...768 floats]}

        for doc_id, vec_obj in zip(ids, vectors):
            vec = vec_obj["embedding"]
            vec_str = "[" + ",".join(map(str, vec)) + "]"
            cur.execute(
                "UPDATE scouting_documents SET embedding = %s::vector WHERE id = %s",
                (vec_str, doc_id),
            )
        conn.commit()
        print(f"  ✅ Batch {i//BATCH + 1}: embedded {len(batch)} documents")

    cur.close()
    conn.close()
    print("🎉 All embeddings stored in pgvector!")


if __name__ == "__main__":
    main()
