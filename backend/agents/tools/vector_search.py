import uuid

from django.db import connection
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from psycopg.types.json import Jsonb


def embed_and_store(job_id: str, document_id: str, chunks: list[dict], source_url: str) -> None:
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    texts = [chunk["content"] for chunk in chunks]
    vectors = embeddings.embed_documents(texts) if texts else []

    with connection.cursor() as cursor:
        for chunk, vector in zip(chunks, vectors, strict=True):
            metadata = {"document_id": document_id, "chunk_index": chunk["index"]}
            cursor.execute(
                """
                INSERT INTO document_chunks (id, job_id, content, source_url, metadata, embedding)
                VALUES (%s, %s, %s, %s, %s, %s::vector)
                """,
                [
                    str(uuid.uuid4()),
                    job_id,
                    chunk["content"],
                    source_url,
                    Jsonb(metadata),
                    _vector_literal(vector),
                ],
            )


def search_domain_chunks(domain: str, query_embedding: list, limit: int = 5) -> list[dict]:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT id AS chunk_id, content, source_url, metadata,
                   1 - (embedding <=> %s::vector) AS score
            FROM domain_chunks
            WHERE domain = %s
            ORDER BY score DESC
            LIMIT %s
            """,
            [_vector_literal(query_embedding), domain, limit],
        )
        return [
            {
                "chunk_id": str(row[0]),
                "chunk_text": row[1],
                "source": row[2],
                "score": float(row[4]),
            }
            for row in cursor.fetchall()
        ]


def _vector_literal(vector: list[float]) -> str:
    return "[" + ",".join(str(value) for value in vector) + "]"
