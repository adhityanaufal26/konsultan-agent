-- Enable pgvector for semantic search on the knowledge base.
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Application tables are created via Alembic migrations (Phase 3).
-- This init script only ensures required extensions exist.
