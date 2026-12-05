# MedDesk AI — Smart Diagnostic & Clinic Assistant

**MedDesk AI** is a production-ready AI Agent backend and front-desk assistant built with **FastAPI**, **PostgreSQL (`pgvector`)**, **Groq LLM (`openai/gpt-oss-120b`)**, **Google Gemini Embeddings (`gemini-embedding-001`)**, and **Model Context Protocol (MCP)**. It enables outpatient clinics and diagnostic centers to automate patient preparation guidance (via RAG over Standard Operating Procedures), manage medical service catalogs, and handle patient appointments through both REST APIs and tool-calling AI chat.

---

## Submission Links

- **Live Frontend Web UI:** https://rubina23.github.io/meddesk-ai/
- **Live Backend & Swagger UI:** [https://meddesk-ai-1.onrender.com/docs](https://meddesk-ai-1.onrender.com/docs)
- **GitHub Repository:** https://github.com/rubina23/meddesk-ai
<!--- **Demo Video (Google Drive):** `<ADD_YOUR_GOOGLE_DRIVE_VIDEO_LINK_HERE>` _(Ensure sharing is set to "Anyone with the link can view")_-->
- **Frontend UI:** Open `index.html` locally or via GitHub Pages (connects directly to the live Render API).

---

## Business Case & Commercial Viability (Sellable Product)

- **Target Customer:** Mid-sized private diagnostic centers, pathology labs, and outpatient clinics in district and divisional cities across Bangladesh (e.g., Sylhet, Chattogram, Rajshahi, Khulna) that handle 100–500+ daily patient inquiries.
- **Real Problem Solved:** Front-desk receptionists spend hours every day repeatedly answering phone and desk queries about test fasting rules (e.g., Lipid Profile, FBS, Ultrasound bladder preparation), service fees, and report turnaround times. Verbal miscommunication frequently leads to improperly prepared patients, sample rejection, and wasted clinic slots.
- **Realistic Day-to-Day Usage:**
  - **Admins** maintain the clinic's diagnostic service catalog (codes, departments, pricing, turnaround hours) and upload official clinical SOP documents.
  - **Reception Staff** book and track patient appointments and use the AI Front-Desk Assistant to verify preparation rules instantly.
  - **Patients / Front-Desk Kiosks** query test requirements and available services in natural language without hallucinated medical advice.
- **Business Model:** B2B SaaS subscription priced at **BDT 2,500 / month per clinic branch** (covering hosting, vector storage, and AI usage) plus a **BDT 5,000 one-time onboarding fee** for digitizing and ingesting the clinic's existing SOP manuals and test price lists.
- **Why Clinics Pay Over Paper, Excel, or Facebook Pages:** Unlike static spreadsheets or manual reception logs, MedDesk AI enforces strict grounding in approved clinic SOPs (explicitly stating when information is unavailable rather than guessing), integrates live appointment/service lookup via tool calling, and works 24/7 across web UI and MCP-compatible AI clients.

---

## System Architecture & DataFlows

```text
┌─────────────────────┐        ┌──────────────────────────────────────────┐
│  Web UI (index.html)│        │           FastAPI (/api/v1)              │
│  Swagger (/docs)    │───────▶│  Controllers ─▶ Depends (Auth/DB/Role)   │
│  MCP Clients (/mcp) │        └────────────────────┬─────────────────────┘
└─────────────────────┘                             │
                                    ┌───────────────┴───────────────┐
                                    ▼                               ▼
                      ┌──────────────────────────┐    ┌──────────────────────────┐
                      │   Domain & Agent Logic   │    │     MCP Server Layer     │
                      │  • Services Catalog      │    │  • HTTP (/mcp) & stdio   │
                      │  • Appointments          │    │  • Tools, Resource, Prompt│
                      │  • Knowledge (RAG)       │    └────────────┬─────────────┘
                      │  • Agent Orchestrator    │                 │
                      └──────┬────────────┬──────┘                 │
                             │            │                        │
              ┌──────────────┘            └──────────────┐         │
              ▼                                          ▼         ▼
┌───────────────────────────┐              ┌──────────────────────────────┐
│   External AI Providers   │              │  PostgreSQL 16 + pgvector    │
│  • Groq (openai/gpt-oss-  │              │  • users (argon2/bcrypt JWT) │
│    120b) — Chat & Tools   │              │  • medical_services          │
│  • Gemini (embedding-001, │              │  • appointments              │
│    384-d) — Embeddings    │              │  • sop_chunks (vector(384))  │
└───────────────────────────┘              └──────────────────────────────┘
```

### Core DataFlows

1. **API CRUD Flow:** `Client` → `Controller (/api/v1/...)` → `Depends (DB session, JWT user, role check)` → `Service` → `Repository` → `PostgreSQL` → `Pydantic Response`.
2. **Agent Chat + Tool Calling Flow:** `Client` → `Agent Controller` → `Agent Service` → `app/integrations/llm/` (Groq) → Model selects database-backed tool (`search_medical_services`, `lookup_appointments`.) → `Repository` executes SQL query → Tool output sent back to LLM → Grounded final response with `tools_used` trace.
3. **RAG Pipeline Flow:** `Admin` ingests SOP text → Chunked (`350` chars, `50` overlap) → Embedded via `app/integrations/embeddings/` (Gemini `384` dims) → Stored in `sop_chunks` (`pgvector`) → User query embedded → Cosine similarity retrieval → LLM answers strictly from retrieved chunks (or states if no relevant SOP is found).
4. **MCP Flow:** `MCP Client` connects via Streamable HTTP (`/mcp`) or `stdio` → Invokes MCP Tools, Resource, or Prompt → Calls real Domain/Knowledge Services → Queries PostgreSQL.
5. **Authentication & RBAC Flow:** `POST /auth/register` hashes passwords and stores user role (`admin` or `staff`) → `POST /auth/login` returns identical error messages for invalid email/password and issues a signed expiring JWT → Protected routes verify JWT and read user role from the database (`admin` required for catalog/SOP writes).

---

## Tech Stack

- **Backend Framework:** FastAPI (Python 3.12+), managed with `uv` (`pyproject.toml` & `uv.lock`)
- **Database & ORM:** PostgreSQL with `pgvector`, Async SQLAlchemy (`asyncpg`), Alembic migrations
- **LLM & Embeddings:** Groq API (`openai/gpt-oss-120b`) for agent reasoning & tool calling; Google Gemini API (`gemini-embedding-001`, 384 dimensions) for semantic vector embeddings
- **MCP Server:** Official MCP Python SDK (FastMCP) supporting both HTTP (`/mcp`) and `stdio` transports
- **Frontend UI:** Single-page responsive dashboard (`index.html`) built with Tailwind CSS & Vanilla JS, hosted on GitHub Pages
- **Containerization & Hosting:** Docker, Docker Compose, Render Cloud

---

## Project Structure

```text
meddesk-ai/
├── alembic/                    # Database migrations (Alembic)
├── app/
│   ├── shared/                   # Settings (pydantic-settings), security, custom exceptions
│   ├── integrations/
│   │   ├── embeddings/         # Gemini embedding client (384 dimensions)
│   │   └── llm/                # Groq OpenAI-compatible chat & tool-calling client
│   ├── mcp_server/             # MCP tools, resources, prompts (HTTP /mcp & stdio)
│   ├── modules/
│   │   ├── agent/              # Chat orchestrator, system prompt, DB tool definitions
│   │   ├── appointments/       # Controllers, services, repositories, schemas, models
│   │   ├── auth/               # JWT auth, password hashing, RBAC dependencies
│   │   ├── knowledge/          # SOP ingestion, chunking, pgvector similarity search
│   │   └── services_catalog/   # Medical services CRUD (admin writes, public/staff reads)
│   ├── scripts/                # Seed data & SOP ingestion scripts
│   └── main.py                 # FastAPI entrypoint, global exception handlers, /mcp mount
├── index.html                  # Interactive Web Frontend (Chat, Services, Appointments, RAG)
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
└── .env.example
```

### Exposed MCP Capabilities

---

The MCP server (`app/mcp_server/server.py`) connects directly to the PostgreSQL database via `SessionLocal` and domain services, supporting both **Streamable HTTP (`/mcp`)** and **`stdio`** transports:

- **MCP Tools (2):**
  - `list_services_tool(search, department)` — Queries the `ServiceCatalogService` to search available medical services/tests by keyword or department, returning `id`, `code`, `name`, `department`, `price`, and `turnaround_hours`.
  - `get_appointments_tool(patient_name, status)` — Queries the `AppointmentService` to retrieve patient appointments filtered by `patient_name` or `status` (`scheduled`, `completed`, `cancelled`).
- **MCP Resource (1):**
  - `meddesk://sop/overview` (`sop_overview_resource`) — Exposes a read-only overview of ingested clinic SOP documents and stored chunks from PostgreSQL (`KnowledgeRepository`).
- **MCP Prompt (1):**
  - `clinic_triage_prompt(patient_complaint, department)` — Generates a structured front-desk and triage checklist prompt guiding staff through urgent red-flag checks, service pricing/turnaround verification, and SOP-grounded next steps.

## Local Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/rubina23/meddesk-ai.git
cd meddesk-ai
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your secrets (the application validates required secrets at startup via `pydantic-settings` and refuses to start if missing):

```bash
cp .env.example .env
```

Required variables in `.env`:

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/meddesk
JWT_SECRET_KEY=your-strong-random-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=60

LLM_API_KEY=your-groq-api-key
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=openai/gpt-oss-120b

EMBEDDING_API_KEY=your-gemini-api-key
EMBEDDING_MODEL=gemini-embedding-001
EMBEDDING_DIM=384
```

### 3. Run with Docker Compose (Recommended)

Start the FastAPI backend, and PostgreSQL (`pgvector`) database (Alembic migrations run automatically on backend startup):

```bash
docker compose up --build -d
```

### 4. Run Database Migrations, Seed Data & SOP Ingestion

```bash
docker compose exec backend uv run alembic upgrade head
docker compose exec backend uv run python -m app.scripts.seed
docker compose exec backend uv run python -m app.scripts.ingest_sop
```

The API will be available at `http://localhost:8000/docs` and the MCP endpoint at `http://localhost:8000/mcp`.

---

## Running MCP Server (`stdio` Mode)

In addition to the mounted HTTP endpoint (`/mcp`), the MCP server can be launched directly over `stdio` for desktop MCP clients:

```bash
uv run python -m app.mcp_server.server
```

---

## API Overview

Full interactive API documentation and live testing are available via **[Swagger UI](https://meddesk-ai-1.onrender.com/docs)**. Aside from `GET /health`, all domain endpoints are versioned under `/api/v1`:

| Module                  | Endpoints                                                                                | Access                                |
| :---------------------- | :--------------------------------------------------------------------------------------- | :------------------------------------ |
| **Health**              | `GET /health`                                                                            | Public                                |
| **Authentication**      | `POST /auth/register`, `POST /auth/login`, `GET /auth/me`                                | Public / JWT                          |
| **Medical Services**    | `GET /services`, `POST /services`, `GET`, `PATCH`, `DELETE /services/{service_id}`       | Staff (Read) / Admin (Write)          |
| **Appointments**        | `GET`, `POST /appointments`, `GET`, `PATCH`, `DELETE /appointments/{appointment_id}`     | Authenticated (`STAFF` / `ADMIN`)     |
| **SOP Knowledge (RAG)** | `POST /knowledge/ingest`, `GET /knowledge/search`, `DELETE /knowledge/chunks/{chunk_id}` | Admin (Write/Delete) / Staff (Search) |
| **AI Agent Chat**       | `POST /agent/chat`                                                                       | Authenticated (`STAFF` / `ADMIN`)     |

<!--
## API Endpoints & Example Requests

All domain and agent endpoints are versioned under `/api/v1`.

### 1. Authentication

- **Register (`POST /api/v1/auth/register`):**
  ```bash
  curl -X POST "https://meddesk-ai-1.onrender.com/api/v1/auth/register"     -H "Content-Type: application/json"     -d '{
      "email": "admin@meddesk.com",
      "password": "StrongPassword123!",
      "full_name": "Clinic Admin",
      "role": "admin"
    }'
  ```
- **Login (`POST /api/v1/auth/login`):**
  ```bash
  curl -X POST "https://meddesk-ai-1.onrender.com/api/v1/auth/login"     -H "Content-Type: application/json"     -d '{
      "email": "admin@meddesk.com",
      "password": "StrongPassword123!"
    }'
  ```
- **Current User (`GET /api/v1/auth/me`):** Returns authenticated user profile and role (`200 OK`).

### 2. Medical Services Catalog (CRUD)

- `GET /api/v1/services` — List services (supports department/search filtering)
- `POST /api/v1/services` — Create a service (**Admin only**, returns `201 Created`):
  ```bash
  curl -X POST "https://meddesk-ai-1.onrender.com/api/v1/services"     -H "Authorization: Bearer <YOUR_JWT_TOKEN>"     -H "Content-Type: application/json"     -d '{
      "code": "LAB-LIPID",
      "name": "Lipid Profile Panel",
      "department": "Pathology",
      "description": "Complete cholesterol panel including HDL, LDL, and triglycerides.",
      "price": 1200,
      "turnaround_hours": 6
    }'
  ```
- `GET /api/v1/services/{service_id}` — Retrieve single service (`404` if missing)
- `PATCH /api/v1/services/{service_id}` — Update service (**Admin only**)
- `DELETE /api/v1/services/{service_id}` — Delete service (**Admin only**)

### 3. Appointments (CRUD)

- `GET /api/v1/appointments` — List scheduled appointments
- `POST /api/v1/appointments` — Book an appointment (`201 Created`):
  ```bash
  curl -X POST "https://meddesk-ai-1.onrender.com/api/v1/appointments"     -H "Authorization: Bearer <YOUR_JWT_TOKEN>"     -H "Content-Type: application/json"     -d '{
      "patient_name": "Tanvir Ahmed",
      "phone": "01711000000",
      "service_id": 1,
      "scheduled_for": "2026-12-05T10:30:00Z",
      "status": "scheduled",
      "notes": "Morning fasting sample collection"
    }'
  ```
- `GET /api/v1/appointments/{appointment_id}` — Get appointment details
- `PATCH /api/v1/appointments/{appointment_id}` — Update status/time
- `DELETE /api/v1/appointments/{appointment_id}` — Cancel/delete appointment

### 4. SOP Knowledge Base (RAG)

- **Ingest SOP Document (`POST /api/v1/knowledge/ingest` — Admin only):**
  ```bash
  curl -X POST "https://meddesk-ai-1.onrender.com/api/v1/knowledge/ingest"     -H "Authorization: Bearer <YOUR_JWT_TOKEN>"     -H "Content-Type: application/json"     -d '{
      "document_title": "Diagnostic Fasting & Preparation SOP",
      "content": "Lipid profile and fasting blood sugar (FBS) tests require 8 to 12 hours of overnight fasting with plain water only. Tea, coffee, milk, and juice are strictly prohibited."
    }'
  ```
- **Semantic Vector Search (`GET /api/v1/knowledge/search?q=lipid+profile+tea`):** Returns top matching SOP chunks from `pgvector`.

### 5. AI Agent Chat (Multi-Turn + RAG + Tool Calling)

- **Chat (`POST /api/v1/agent/chat`):**
  ```bash
  curl -X POST "https://meddesk-ai-1.onrender.com/api/v1/agent/chat"     -H "Authorization: Bearer <YOUR_JWT_TOKEN>"     -H "Content-Type: application/json"     -d '{
      "message": "How many hours of fasting are required for a lipid profile test, and can the patient drink tea?",
      "history": []
    }'
  ```
-->
