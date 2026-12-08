# IT Operations Incident Investigation Agent

An AI-powered IT Operations Incident Investigation Agent built with **Python, LangGraph, FastAPI, Ollama, and PostgreSQL**. The system analyzes simulated application logs, service-health metrics, and historical incidents to generate structured, evidence-based investigation reports.

## Project Overview

IT teams often spend significant time investigating service disruptions, analyzing logs, identifying potential causes, and reviewing historical incidents.

This project demonstrates how a local LLM-powered investigation workflow can assist with that process.

The agent collects simulated operational evidence, organizes relevant findings, generates a structured investigation, and validates its evidence references before creating a pending approval record.

**Project scope:** A portfolio demonstration using simulated, read-only investigation data. It does not connect to or modify production infrastructure.

## Key Features

- **Automated evidence collection:** Analyzes simulated application and database logs.
- **Service health analysis:** Evaluates service status, response times, error rates, and resource metrics.
- **Historical incident search:** Finds relevant examples from a synthetic incident dataset.
- **LangGraph workflow:** Organizes the investigation into a structured sequence of processing steps.
- **Local LLM reasoning:** Uses Ollama with Llama 3.2 to generate investigation summaries and suspected root causes.
- **Evidence catalog:** Assigns unique identifiers to collected evidence.
- **Evidence selection:** Prioritizes relevant evidence for LLM analysis.
- **Response validation:** Uses Pydantic to validate the generated investigation structure.
- **Evidence verification:** Checks that referenced evidence IDs exist in the evidence catalog.
- **Read-only recommendations:** Includes safeguards against selected configuration-changing and remediation recommendations.
- **Approval workflow:** Demonstrates pending, approved, and rejected review states.
- **REST API:** Provides FastAPI endpoints for incidents and approval records.

## System Architecture

```mermaid
flowchart TD
    A[Incident Information] --> B[Investigation Service]
    B --> C[LangGraph Workflow]

    C --> D[Log Analyzer]
    C --> E[Health Monitor]
    C --> F[Historical Incident Search]

    D --> G[Evidence Collection]
    E --> G
    F --> G

    G --> H[Evidence Catalog]
    H --> I[Evidence Selector]
    I --> J[Ollama - Llama 3.2]

    J --> K[Pydantic Response Validation]
    K --> L[Evidence Reference Validation]
    L --> M[Investigation Result]

    M --> N[Pending Approval]
    
    O[FastAPI] --> P[Incident API]
    O --> Q[Approval API]
    P --> R[(PostgreSQL)]
```

*The investigation service and the HTTP API are currently separate parts of the implementation. The investigation pipeline is not exposed through a dedicated FastAPI investigation endpoint.*

## Investigation Workflow

1. Receive the service name and reported symptoms.
2. Analyze simulated application and database logs.
3. Inspect simulated service-health metrics.
4. Search historical incident records.
5. Build a structured evidence catalog.
6. Select relevant evidence for analysis.
7. Send the selected evidence to the local LLM.
8. Generate a structured investigation response.
9. Validate the response using Pydantic.
10. Verify that evidence references are valid.
11. Create a pending approval record.

The generated investigation includes:

- Investigation summary
- Suspected root cause
- Confidence score
- Supporting evidence IDs
- Recommended next investigative steps

A suspected root cause is a hypothesis, not a confirmed diagnosis.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Core development |
| LangGraph | Investigation workflow orchestration |
| LangChain Ollama | Local LLM integration |
| Ollama | Local model runtime |
| Llama 3.2 | Investigation reasoning |
| FastAPI | REST API |
| Pydantic | Data validation |
| SQLAlchemy | Database ORM |
| PostgreSQL | Incident and investigation-report storage |
| AsyncPG | Asynchronous PostgreSQL connectivity |
| Pytest | Automated testing |
| HTTPX | API testing support |

## Project Structure

```text
it-operations-incident-agent/
│
├── app/
│   ├── agent/
│   │   ├── evidence_catalog.py
│   │   ├── evidence_selector.py
│   │   ├── evidence_validator.py
│   │   ├── graph.py
│   │   ├── investigation.py
│   │   └── reasoning.py
│   │
│   ├── api/
│   │   └── routes/
│   │       ├── approvals.py
│   │       └── incidents.py
│   │
│   ├── config/
│   │   └── settings.py
│   │
│   ├── database/
│   │   ├── init_db.py
│   │   └── session.py
│   │
│   ├── models/
│   │   ├── approval_schema.py
│   │   ├── incident.py
│   │   ├── investigation.py
│   │   ├── investigation_schema.py
│   │   └── schemas.py
│   │
│   ├── services/
│   │   ├── approval_service.py
│   │   └── incident_service.py
│   │
│   ├── tools/
│   │   ├── health_monitor.py
│   │   ├── historical_search.py
│   │   └── log_analyzer.py
│   │
│   └── main.py
│
├── data/
│   ├── incidents/
│   │   ├── historical_incidents.json
│   │   └── service_health.json
│   │
│   └── logs/
│       ├── database_service_logs.json
│       └── payment_api_logs.json
│
├── tests/
│
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

## Prerequisites

Install the following before running the project:

- Python 3.11
- PostgreSQL
- Ollama
- Git

Download and install Ollama from:

https://ollama.com/

Download the local model:

```powershell
ollama pull llama3.2:latest
```

Ensure the Ollama service is running before executing an investigation.

## Installation and Setup

### 1. Clone the repository

```powershell
git clone https://github.com/Purushoth997/IT-Operations-Incidents-Agent.git

cd IT-Operations-Incidents-Agent
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the PostgreSQL connection string with your local database credentials.

Example format:

```env
APP_NAME=IT Operations Incident Investigation Agent
APP_ENV=development
APP_HOST=127.0.0.1
APP_PORT=8001

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:latest

DATABASE_URL=postgresql+asyncpg://postgres:YOUR_LOCAL_PASSWORD@localhost:5432/incident_agent_db

LOG_LEVEL=INFO
```

Replace the database password placeholder with your own local PostgreSQL password. Never commit `.env` to GitHub.

### 5. Create the PostgreSQL database

Create a PostgreSQL database named:

```text
incident_agent_db
```

You can create it through pgAdmin or your PostgreSQL command-line tools.

### 6. Initialize database tables

Run:

```powershell
python -m app.database.init_db
```

The initialization script creates the SQLAlchemy tables.

Expected tables:

- `incidents`
- `investigation_reports`

### 7. Start the FastAPI application

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Application URL:

http://127.0.0.1:8001

Swagger API documentation:

http://127.0.0.1:8001/docs

Health check:

http://127.0.0.1:8001/health

## API Endpoints

### Health

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check application health |

### Incidents

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/incidents/` | Create an incident |
| GET | `/api/v1/incidents/{incident_id}` | Retrieve an incident |
| GET | `/api/v1/incidents/{incident_id}/reports` | Retrieve investigation reports |

### Approvals

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/approvals/{report_id}/create` | Create a pending approval |
| GET | `/api/v1/approvals/{report_id}` | Retrieve an approval |
| POST | `/api/v1/approvals/{report_id}/decision` | Submit an approval decision |
| GET | `/api/v1/approvals/{report_id}/status` | Check approval status |

Use Swagger UI at `/docs` to inspect request schemas and try the endpoints.

**Important:** Creating an incident through the API does not automatically execute the investigation pipeline. The current investigation pipeline is implemented as a Python service function.

## Testing

Run the complete automated test suite:

```powershell
python -m pytest tests/ -v
```

Latest verified test result:

**29 passed**

The tests cover:

- Evidence catalog generation
- Evidence selection and validation
- Investigation response schema validation
- Log analysis
- Service health analysis
- Historical incident search
- LangGraph workflow
- Database and service integration
- Approval service behavior
- Investigation reasoning safeguards
- Full investigation workflow

Database connectivity was also independently verified using the database connection test script.

## Current Limitations

This is a development and portfolio demonstration, not a production incident-management platform.

- Operational logs, service-health metrics, and historical incidents are simulated datasets.
- No live monitoring, cloud infrastructure, or production log integrations are implemented.
- The investigation pipeline is not yet exposed through a dedicated HTTP endpoint.
- The current approval API stores approval records in memory; records are lost when the application restarts.
- Approval records are not yet persisted in PostgreSQL or connected to persisted investigation reports.
- Authentication and role-based authorization are not implemented.
- Recommendations are intended for read-only investigation. The system does not perform automatic remediation.
- Reasoning safeguards are targeted validation checks, not a complete semantic hallucination-detection system.

## Future Improvements

- Expose the investigation workflow through a dedicated FastAPI endpoint.
- Persist approval records and link them to investigation reports.
- Add authentication and role-based access control.
- Integrate real monitoring and log sources.
- Improve investigation evaluation using additional test scenarios.
- Add structured tracing and observability.
- Develop a dashboard for reviewing incidents and investigation reports.

## Project Purpose

This project demonstrates practical skills in:

- Generative AI application development
- Local LLM integration
- LangGraph workflow orchestration
- Evidence-based AI reasoning
- Structured output validation
- FastAPI backend development
- PostgreSQL integration
- Automated testing and reliability safeguards

## Author

**Purushothaman S.**

GitHub: https://github.com/Purushoth997

Project Repository: https://github.com/Purushoth997/IT-Operations-Incidents-Agent
