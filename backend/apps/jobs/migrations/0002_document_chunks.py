from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("jobs", "0001_initial"),
    ]

    operations = [
        migrations.RunSQL(
            sql="CREATE EXTENSION IF NOT EXISTS vector;",
            reverse_sql=migrations.RunSQL.noop,
        ),
        migrations.RunSQL(
            sql="""
            CREATE TABLE document_chunks (
                id UUID PRIMARY KEY,
                job_id UUID NOT NULL REFERENCES jobs_researchjob(id) ON DELETE CASCADE,
                content TEXT NOT NULL,
                source_url TEXT NOT NULL,
                metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
                embedding vector(1536) NOT NULL
            );
            """,
            reverse_sql="DROP TABLE IF EXISTS document_chunks;",
        ),
        migrations.RunSQL(
            sql="""
            CREATE INDEX document_chunks_embedding_cosine_idx
            ON document_chunks
            USING ivfflat (embedding vector_cosine_ops);
            """,
            reverse_sql="DROP INDEX IF EXISTS document_chunks_embedding_cosine_idx;",
        ),
    ]
