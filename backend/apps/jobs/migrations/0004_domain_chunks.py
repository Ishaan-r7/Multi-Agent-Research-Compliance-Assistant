from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("jobs", "0003_uploadeddocument_created_at"),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
            CREATE TABLE IF NOT EXISTS domain_chunks (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                domain VARCHAR(50) NOT NULL,
                content TEXT NOT NULL,
                source_url TEXT,
                metadata JSONB DEFAULT '{}',
                embedding vector(1536)
            );
            CREATE INDEX IF NOT EXISTS domain_chunks_embedding_idx
                ON domain_chunks USING ivfflat (embedding vector_cosine_ops);
            CREATE INDEX IF NOT EXISTS domain_chunks_domain_idx
                ON domain_chunks (domain);
            """,
            reverse_sql="DROP TABLE IF EXISTS domain_chunks;",
        ),
    ]
