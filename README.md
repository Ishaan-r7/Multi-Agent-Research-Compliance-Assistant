# Compliance Assistant

A full-stack AI-powered compliance research platform. Submit a query, get a cited, structured compliance report — automatically.

---

## What it does

Users submit compliance research queries (HIPAA, SOC2, GDPR). A multi-agent LangGraph pipeline researches the query, verifies claims against regulatory documents, and produces a structured report with citations, risk ratings, and recommendations.

Low-confidence runs are paused mid-pipeline for human review before continuing.

---

## Architecture

```
React + Vite (TypeScript)
    ↕ REST + WebSocket
Django 5 + DRF + Django Channels (ASGI)
    ↕
Celery (async agent execution)
    ↕
LangGraph agent pipeline
    → Planner → Retriever → Analyst → Verifier → Confidence Check → [HITL] → Synthesizer
    ↕
PostgreSQL + pgvector (document embeddings)
Redis (Celery broker + WebSocket channel layer)
```

---

## Agent Pipeline

| Node | Role |
|---|---|
| **Planner** | Decomposes the query into 3–5 research sub-tasks |
| **Retriever** | Vector search over uploaded docs + shared regulatory chunks |
| **Analyst** | Writes a structured analysis with inline citations |
| **Verifier** | Checks each citation against source text, computes confidence score |
| **Confidence Check** | Routes to HITL if score < threshold, otherwise continues |
| **HITL** | Pauses pipeline, notifies reviewer via WebSocket, waits for decision |
| **Synthesizer** | Assembles the final `ComplianceReport` and saves to DB |

---

## Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| Backend | Django 5.2, Django REST Framework, Django Channels |
| Task Queue | Celery 5.6, Redis |
| Agent Framework | LangGraph 0.4, LangChain |
| LLM | Google Gemini 2.0 Flash (`gemini-2.0-flash`) |
| Embeddings | Google `models/embedding-001` |
| Database | PostgreSQL 16 + pgvector |
| Containerisation | Docker Compose |

---

## Project Structure

```
.
├── backend/
│   ├── agents/
│   │   ├── nodes/          # Planner, Retriever, Analyst, Verifier, HITL, Synthesizer
│   │   ├── tools/          # vector_search, document_loader, regulatory_loader
│   │   ├── hallucination/  # citation enforcer + output validator
│   │   ├── state.py        # LangGraph AgentState TypedDict
│   │   └── graph.py        # Graph assembly + MemorySaver checkpointer
│   ├── apps/
│   │   ├── accounts/       # JWT auth (register, login, me)
│   │   ├── jobs/           # ResearchJob, UploadedDocument, AgentEvent models + Celery tasks
│   │   ├── hitl/           # HITLReview model + resolve endpoint
│   │   ├── reports/        # ComplianceReport model + PDF export (WeasyPrint)
│   │   └── streaming/      # WebSocket consumer + JWT middleware
│   ├── config/             # Django settings, ASGI, Celery config, URLs
│   └── templates/reports/  # HTML template for PDF export
├── frontend/
│   └── src/
│       ├── pages/          # Dashboard, NewJob, JobDetail, Report, Reviews
│       ├── components/     # AgentStatusPanel, HITLPanel, Navbar, ProtectedRoute
│       ├── store/          # Zustand auth + job stores
│       ├── hooks/          # useJobWebSocket
│       └── api/            # Axios client with JWT interceptor
├── docker-compose.yml
└── .env.example
```

---

## Setup

### Prerequisites
- Docker + Docker Compose
- A Google AI API key ([get one free](https://aistudio.google.com/apikey))

### 1. Clone

```bash
git clone https://github.com/YOUR_USERNAME/compliance-assistant.git
cd compliance-assistant
```

### 2. Configure environment

```bash
cp .env.example .env
```

Open `.env` and set:

```
GOOGLE_API_KEY=your-key-here
DJANGO_SECRET_KEY=change-me-to-something-random
```

### 3. Start

```bash
docker compose up --build
```

This starts: PostgreSQL, Redis, Django/Daphne (ASGI), Celery worker, and the React frontend.

On first boot Django runs migrations automatically.

### 4. Open

```
http://localhost:5173
```

The app auto-creates a demo user on first load and signs in immediately — no manual login needed.

---

## API Reference

```
POST   /api/auth/register/
POST   /api/auth/login/          → {access, refresh}
GET    /api/auth/me/

GET    /api/jobs/
POST   /api/jobs/                → {title, query, domain}
POST   /api/jobs/<id>/documents/ → multipart PDF/TXT upload
POST   /api/jobs/<id>/run/

GET    /api/hitl/reviews/
POST   /api/hitl/reviews/<id>/resolve/

GET    /api/reports/<job_id>/
GET    /api/reports/<job_id>/export/   → PDF download

WS     ws://localhost:8000/ws/jobs/<job_id>/?token=<jwt>
```

---

## WebSocket Events

```json
{"type": "job_started"}
{"type": "agent_node_update", "node": "planner", "payload": {}}
{"type": "hitl_required", "job_id": "...", "status": "awaiting_review"}
{"type": "job_completed", "status": "completed"}
{"type": "job_failed", "error": "..."}
```

---

## Pre-loading Regulatory Documents

To index HIPAA, SOC2, and GDPR source PDFs into `domain_chunks` (used by the retriever):

```bash
docker compose --profile donotrun run regulatory_indexer
```

This runs once and is idempotent — re-running is safe.

---

## PDF Export

Completed reports can be exported to PDF via:

```
GET /api/reports/<job_id>/export/
```

or by clicking **Export PDF** in the report view. Rendered server-side with WeasyPrint.

---

## License

MIT
