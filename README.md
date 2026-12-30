
# PartSense AI — Automotive Technical Intelligence Assistant

An AI-powered automotive technical-document assistant built using Python, FastAPI, LangGraph, PostgreSQL, pgvector and Retrieval-Augmented Generation (RAG).

PartSense AI retrieves relevant automotive documentation, provides evidence-grounded responses and uses safety guardrails to prevent unsupported technical specifications. When evidence is insufficient, it creates a human-review escalation record.

**Project type:** Independent AI Engineering portfolio project  
**Current status:** Working local MVP  
**LLM mode:** Mock provider by default  
**Embedding mode:** Local BGE embeddings

---

## 1. Project Overview

Automotive technical information is distributed across manuals, technical documents and component catalogues.

PartSense AI explores how AI can make this information searchable and accessible through a conversational interface.

The application currently supports:

- Automotive document ingestion.
- Text extraction and chunking.
- Vector embeddings.
- Semantic document retrieval.
- LangGraph-based workflow orchestration.
- Evidence sufficiency guardrails.
- Safety-critical answer abstention.
- Human-in-the-loop escalation.
- Technician-facing escalation APIs.

---

## 2. Architecture

```text
                 User
                   |
                   v
             FastAPI Backend
                   |
                   v
             LangGraph Agent
                   |
                   v
             Document Retrieval
                   |
                   v
          PostgreSQL + pgvector
                   |
                   v
          Evidence Sufficiency
               Guardrails
                   |
             +-----+-----+
             |           |
             v           v
        Evidence      Insufficient
        available      evidence
             |           |
             v           v
        LLM Provider   Human Review
             |           |
             v           v
         Response    Escalation DB
```

---

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| API framework | FastAPI |
| Agent orchestration | LangGraph |
| Database | PostgreSQL |
| Vector search | pgvector |
| Local embeddings | BAAI/bge-small-en-v1.5 |
| Cloud LLM adapter | Amazon Bedrock |
| Containerisation | Docker Compose |
| Testing | Pytest |
| API documentation | Swagger / OpenAPI |

---

## 4. RAG Pipeline

The application follows a Retrieval-Augmented Generation workflow.

1. Documents are ingested through the ingestion pipeline.
2. Text is extracted and divided into chunks.
3. Chunks are converted into vector embeddings.
4. Embeddings are stored in PostgreSQL using pgvector.
5. A user submits an automotive question.
6. The retriever searches for relevant document chunks.
7. Retrieved evidence is passed to the agent workflow.
8. Guardrails check whether certain safety-critical specifications are supported.
9. The configured LLM provider generates an answer when appropriate.

---

## 5. Agent Workflow and Guardrails

LangGraph coordinates retrieval and answer generation.

The current implementation includes checks for:

- Missing retrieved evidence.
- Unsupported brake-pad minimum thickness.
- Missing torque specifications.
- Missing VIN-specific replacement part numbers.

When evidence is insufficient, the system abstains instead of inventing a technical specification.

---

## 6. Human-in-the-Loop Escalation

When human review is required, the application stores an escalation record in PostgreSQL.

The escalation record includes:

- Event ID.
- Original question.
- Reason for escalation.
- Current status.
- Creation timestamp.

Technician-facing API endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/escalations` | List open or resolved escalations |
| PATCH | `/escalations/{event_id}` | Mark an open escalation as resolved |

Note: Technician authentication and authorisation are not yet implemented.

---

## 7. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/chat` | Submit an automotive question |
| POST | `/documents/ingest` | Upload a document |
| GET | `/parts` | Retrieve sample parts |
| GET | `/vehicles` | Retrieve sample vehicles |
| GET | `/escalations` | View escalation records |
| PATCH | `/escalations/{event_id}` | Resolve an escalation |

Interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

---

## 8. Local Setup

### Requirements

- Python 3.12
- Docker Desktop
- PostgreSQL with pgvector through Docker Compose

### Installation

Clone the repository and enter the project directory.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create the environment file:

```powershell
Copy-Item .env.example .env
```

Start the database:

```powershell
docker compose up -d db
```

Ingest the sample documents:

```powershell
python -m scripts.ingest
```

Start the API:

```powershell
uvicorn app.main:app --reload
```

Open:

`http://127.0.0.1:8000/docs`

---

## 9. Running Tests

Run the test suite:

```powershell
python -m pytest tests/ -v
```

Latest recorded test result:

**8 passed**

---

## 10. Current Provider Configuration

The default configuration is designed for local development.

```env
LLM_PROVIDER=mock
EMBEDDING_PROVIDER=local
```

Mock mode verifies the application workflow without invoking a paid cloud LLM.

The Amazon Bedrock adapter is included in the codebase, but live Bedrock inference has not been validated as part of the current demonstration.

No AWS infrastructure is automatically provisioned by this project.

---

## 11. Project Limitations and Future Improvements

This is an independent portfolio MVP, not a production automotive service.

Current limitations:

- Synthetic demonstration manuals and vehicle catalogue data.
- Limited evidence sufficiency rules.
- No live supplier catalogue integration.
- No verified real-world parts compatibility service.
- No technician authentication or authorisation.
- No production monitoring or tenant isolation.
- No validated live Bedrock deployment.

Potential future development:

- More comprehensive automotive document processing.
- Hybrid retrieval and reranking.
- Advanced agentic workflows.
- Verified vehicle and parts compatibility.
- Supplier catalogue integration.
- Technician authentication and audit trails.
- Public automotive knowledge platform.

---

## 12. Safety and Data Integrity

Automotive repair specifications and parts compatibility must be verified against authoritative, vehicle-specific OEM documentation.

The application is an educational and engineering demonstration. It must not be treated as a substitute for professional automotive inspection or manufacturer service procedures.

---

## Author

Independent AI Engineering Project.

Built to explore RAG systems, agent orchestration, vector retrieval, evidence-based guardrails and human-in-the-loop workflows.
