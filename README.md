<div align="center">

# 🧠 AI Talent Intelligence System

**Enterprise-grade multi-agent platform for automated candidate screening**

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.116-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-412991?logo=openai&logoColor=white)](https://openai.com)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://docker.com)
[![Tests](https://img.shields.io/badge/Tests-pytest-0A9EDC?logo=pytest&logoColor=white)](tests/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

*An AI-powered recruitment assistant that combines multi-agent orchestration, RAG retrieval, and persistent memory to deliver structured candidate evaluations against job descriptions.*

</div>

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Features](#features)
- [Getting Started](#getting-started)
- [API Reference](#api-reference)
- [Testing](#testing)
- [How It Works](#how-it-works)
- [Project Structure](#project-structure)
- [Future Roadmap](#future-roadmap)

---

## Overview

This system simulates a **production-ready hiring assistant** capable of:

- 📄 Parsing candidate CVs from PDF files
- 🔍 Evaluating candidates against specific job descriptions
- 🧩 Retrieving contextual hiring knowledge via vector search
- 💾 Persisting evaluation history for future reference
- 🎯 Generating tailored interview questions
- ✅ Producing structured hiring recommendations with confidence scores

> The goal is to demonstrate how modern AI systems — LLMs, RAG, and agent orchestration — can be integrated into real enterprise workflows.

---

## Architecture

```text
┌─────────────────────────────────────┐
│         Streamlit Frontend          │  ← Interactive UI (port 8501)
└──────────────┬──────────────────────┘
               │ HTTP
               ▼
┌─────────────────────────────────────┐
│          FastAPI Backend            │  ← REST API (port 8000)
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│          Service Layer              │
│  ┌───────────┬───────────┬────────┐ │
│  │  Agent    │  Memory   │  RAG   │ │
│  │  Service  │  Service  │ Service│ │
│  └───────────┴───────────┴────────┘ │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│        Persistence Layer            │
│  ┌────────────┐  ┌────────────────┐ │
│  │   SQLite   │  │  ChromaDB      │ │
│  │  (History) │  │  (Vectors)     │ │
│  └────────────┘  └────────────────┘ │
└─────────────────────────────────────┘
```

Each layer is **fully decoupled** — services can be swapped independently without affecting the rest of the system.

---

## Tech Stack

| Layer | Technology | Role |
|-------|-----------|------|
| **Frontend** | Streamlit | Interactive UI with file upload and results display |
| **API** | FastAPI | RESTful endpoints with auto-generated Swagger docs |
| **AI Agent** | OpenAI GPT-4o-mini | Structured candidate analysis with JSON output |
| **RAG** | LangChain + ChromaDB | Contextual retrieval from past analyses |
| **Memory** | SQLite | Persistent storage of evaluation history |
| **Infrastructure** | Docker Compose | Multi-service containerized deployment |

---

## Features

### 🤖 Multi-Agent Candidate Evaluation

Specialized agents simulate a professional recruiting workflow:

| Agent | Responsibility |
|-------|---------------|
| **Recruiter Agent** | Evaluates overall candidate fit |
| **Technical Agent** | Assesses technical skills and experience |
| **Interview Agent** | Generates tailored interview questions |

### 🔎 Retrieval-Augmented Generation (RAG)

The system retrieves relevant hiring knowledge before evaluating a candidate — including ideal candidate traits, interview policies, and historical hiring patterns.

### 💾 Persistent Memory

Every candidate evaluation is stored and can be retrieved later:

| Field | Description |
|-------|-------------|
| `candidate_name` | Extracted from CV |
| `score` | Compatibility rating (1–10) |
| `recommendation` | Hire / Maybe / Reject |
| `strengths` | Key candidate strengths |
| `weaknesses` | Areas of concern |
| `interview_questions` | Suggested questions |
| `timestamp` | Evaluation date |

### 🐳 Dockerized Deployment

One-command deployment with `docker compose up --build` — health checks, named volumes, non-root containers, and service networking included.

---

## Getting Started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- *(Optional)* An [OpenAI API key](https://platform.openai.com/api-keys) for real AI analysis

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/ai-talent-system.git
cd ai-talent-system
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and add your API key (the system works in **demo mode** without one):

```env
OPENAI_API_KEY=sk-your-key-here
```

### 3. Launch with Docker

```bash
docker compose up --build
```

### 4. Open the application

| Service | URL |
|---------|-----|
| **Frontend** | [http://localhost:8501](http://localhost:8501) |
| **API Docs** | [http://localhost:8000/docs](http://localhost:8000/docs) |

### Useful Commands

A `Makefile` is included for convenience:

```bash
make build     # Rebuild images and start
make up        # Start all services
make down      # Stop all services
make logs      # Follow backend logs
make test      # Run test suite
make status    # Show container status
make clean     # Remove containers and volumes
```

Or use Docker Compose directly:

```bash
docker compose up -d              # Run in background
docker compose down               # Stop all services
docker compose logs -f backend    # Follow backend logs
docker compose ps                 # Check service status
```

---

## API Reference

### `POST /analyze` — Analyze Candidate

**Input:** Multipart form with PDF file + job description text

**Response:**

```json
{
  "success": true,
  "mode": "ai",
  "result": {
    "candidate_name": "John Doe",
    "job_title": "Senior Python Developer",
    "score": 8,
    "recommendation": "Strong Yes",
    "summary": "Highly qualified candidate with...",
    "strengths": ["5+ years Python", "FastAPI experience"],
    "weaknesses": ["Limited cloud exposure"],
    "interview_questions": ["Describe your experience with..."]
  }
}
```

### `GET /analyze/{id}` — Get Analysis Detail

Returns the complete stored analysis for a given ID, including all result fields.

### `GET /history` — Retrieve Past Analyses

### `GET /health` — Service Health Check

> Full interactive documentation available at [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Testing

The project includes a comprehensive test suite using **pytest**:

```bash
# Run all tests
python -m pytest tests/ -v

# Or via Makefile
make test
```

| Test File | Coverage |
|-----------|----------|
| `test_api.py` | All 4 API endpoints (health, analyze, history, detail) |
| `test_agent_service.py` | Demo result generation, edge cases |
| `test_schemas.py` | Pydantic validation, score boundaries |

---

## How It Works

```
1. Upload CV (PDF)          →  PDF text extraction
2. Paste job description    →  Input validation
3. AI agents evaluate       →  GPT-4o-mini structured analysis
4. RAG retrieves context    →  ChromaDB similarity search
5. Memory stores result     →  SQLite persistence
6. System returns report    →  Score + strengths + questions
```

---

## Project Structure

```
ai_talent_system/
├── backend/
│   ├── config.py                # Pydantic settings (env vars)
│   ├── main.py                  # FastAPI app & endpoints
│   ├── schemas.py               # Request/response models
│   ├── services/
│   │   ├── agent_service.py     # OpenAI GPT-4o orchestration
│   │   ├── memory_service.py    # SQLite persistence layer
│   │   └── rag_service.py       # ChromaDB vector retrieval
│   └── utils/
│       └── pdf_parser.py        # PDF text extraction
│
├── frontend/
│   └── app.py                   # Streamlit premium UI
│
├── tests/
│   ├── test_api.py              # API endpoint tests
│   ├── test_agent_service.py    # Agent service unit tests
│   └── test_schemas.py          # Schema validation tests
│
├── docker-compose.yml           # Multi-service orchestration
├── backend.Dockerfile           # Backend container image
├── frontend.Dockerfile          # Frontend container image
├── Makefile                     # Developer shortcuts
├── .dockerignore                # Clean build context
├── .env.example                 # Environment template
├── requirements.txt             # Pinned Python dependencies
└── README.md
```

---

## Future Roadmap

- [x] Docker + Docker Compose deployment
- [x] pytest test suite
- [x] Analysis detail endpoint
- [ ] PostgreSQL for production database
- [ ] Redis caching layer
- [ ] JWT authentication & role-based access
- [ ] Asynchronous task processing (Celery)
- [ ] Recruiter analytics dashboard
- [ ] Batch processing & candidate ranking
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Structured logging & monitoring (Prometheus)

---

## Design Principles

| Principle | Implementation |
|-----------|---------------|
| **Separation of Concerns** | UI, API, services, and persistence are fully decoupled |
| **Graceful Degradation** | Demo mode when no API key; empty RAG when vector store is empty |
| **Typed Contracts** | Pydantic schemas enforce consistent API responses |
| **Test Coverage** | pytest suite validates endpoints, schemas, and services |
| **Security** | Non-root Docker containers, `.env`-based secret management |
| **Reproducibility** | Pinned dependencies, Docker volumes, deterministic builds |

---

## License

This project is licensed under the [MIT License](LICENSE).
