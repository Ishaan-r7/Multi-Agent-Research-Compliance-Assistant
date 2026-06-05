import logging
import tempfile
import uuid

import requests
from django.db import connection
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from psycopg.types.json import Jsonb

from agents.tools.document_loader import chunk_text, extract_text
from agents.tools.vector_search import _vector_literal

logger = logging.getLogger(__name__)

REGULATORY_SOURCES = {
    "HIPAA": [
        {
            "url": "https://www.hhs.gov/sites/default/files/ocr/privacy/hipaa/administrative/securityrule/securityrulepdf.pdf",
            "label": "HIPAA Security Rule",
        },
    ],
    "SOC2": [
        {
            "url": "https://us.aicpa.org/content/dam/aicpa/interestareas/frc/assuranceadvisoryservices/downloadabledocuments/trust-services-criteria.pdf",
            "label": "AICPA Trust Services Criteria",
        },
    ],
    "GDPR": [
        {
            "url": "https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32016R0679",
            "label": "GDPR Full Text",
        },
    ],
}


def download_and_extract(url: str) -> str:
    tmp_path = None
    try:
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(response.content)
            tmp_path = tmp.name
        return extract_text(tmp_path)
    except Exception:
        logger.exception("Failed to download or extract %s", url)
        return ""
    finally:
        if tmp_path:
            import os
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def already_indexed(domain: str) -> bool:
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM domain_chunks WHERE domain = %s", [domain])
        (count,) = cursor.fetchone()
    return count > 0


def index_domain(domain: str, sources: list) -> None:
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")

    for source in sources:
        if already_indexed(domain):
            logger.info("domain_chunks already indexed for %s — skipping", domain)
            return

        text = download_and_extract(source["url"])
        if not text.strip():
            logger.warning("Empty text extracted from %s (%s) — skipping", source["label"], source["url"])
            continue

        chunks = chunk_text(text)
        texts = [chunk["content"] for chunk in chunks]
        vectors = embeddings.embed_documents(texts) if texts else []

        with connection.cursor() as cursor:
            for chunk, vector in zip(chunks, vectors, strict=True):
                metadata = {"label": source["label"], "chunk_index": chunk["index"]}
                cursor.execute(
                    """
                    INSERT INTO domain_chunks (id, domain, content, source_url, metadata, embedding)
                    VALUES (%s, %s, %s, %s, %s, %s::vector)
                    """,
                    [
                        str(uuid.uuid4()),
                        domain,
                        chunk["content"],
                        source["url"],
                        Jsonb(metadata),
                        _vector_literal(vector),
                    ],
                )

        logger.info("Indexed %d chunks for %s from %s", len(chunks), domain, source["label"])


def index_all_regulatory_sources() -> None:
    for domain, sources in REGULATORY_SOURCES.items():
        try:
            index_domain(domain, sources)
        except Exception:
            logger.exception("Failed to index domain %s — continuing", domain)
