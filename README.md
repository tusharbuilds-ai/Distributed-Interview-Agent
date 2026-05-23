# InterAgent

A distributed, stateful AI interview system built using FastAPI, Redis workers, WebSockets, Retrieval-Augmented Generation (RAG), and agentic orchestration.

InterAgent retrieves candidate context from uploaded resumes, maintains interview state, generates contextual interview questions, and orchestrates the interview workflow through a distributed event-driven architecture.

> This project is currently under active development.

---

## Architecture

```text
Client
  │
  ▼
WebSocket Gateway
  │
  ▼
Mediator Worker
  │
  ├─────────────► Retrieval Worker
  │                    │
  │                    ▼
  │               ChromaDB
  │
  ├─────────────► Summary Generation
  │
  ├─────────────► Question Generation
  │
  └─────────────► Future Services
                       ├─ Follow-up Questions
                       ├─ Evaluation Engine
                       ├─ Feedback Engine
                       └─ TTS/STT
```

---

## Current Features

### Resume Ingestion Pipeline

- PDF document processing
- Text extraction
- Text cleaning
- Chunk generation
- Embedding generation
- ChromaDB storage

### Retrieval Pipeline

- Semantic search over resume data
- Session-aware retrieval
- User-specific filtering
- Redis-backed state management

### Interview State Management

- Persistent interview sessions
- Redis state storage
- Session recovery support
- Conversation history tracking

### Distributed Worker Architecture

- Redis queues
- Worker-based processing
- Event-driven orchestration
- Decoupled service design

### AI Layer

- Resume context summarization
- Context-aware question generation
- LLM integration layer

---

## Tech Stack

### Backend

- Python
- FastAPI
- WebSockets

### Data Layer

- Redis
- ChromaDB

### AI Layer

- Sentence Transformers
- Gemini (Current Testing)
- Local LLM Support (Planned)

### Infrastructure

- Distributed Workers
- Event-Driven Architecture
- Queue-Based Communication

---

## Project Structure

```text
InterAgent/
│
├── api/
├── core/
├── helpers/
├── models/
├── services/
│   ├── services_rag/
│   ├── services_mediator/
│   ├── services_agents/
│   └── services_redis/
│
├── tests/
├── frontend/
│
└── main.py
```

---

## Current Flow

```text
1. User starts interview session

2. WebSocket connection established

3. Mediator checks interview state

4. If state exists:
      Continue interview

5. If state does not exist:
      Retrieve relevant resume chunks

6. Store chunks in interview state

7. Generate summary

8. Generate interview questions

9. Deliver questions to user
```

---

## Planned Features

- Adaptive follow-up questioning
- Candidate evaluation engine
- Interview scoring
- Text-to-Speech (TTS)
- Speech-to-Text (STT)
- Multi-agent interview orchestration
- Local/self-hosted LLM support
- Observability dashboard
- Production deployment

---

## Design Goals

This project is being built to explore:

- Distributed systems
- Event-driven architectures
- Agentic workflows
- Retrieval-Augmented Generation (RAG)
- Stateful AI applications
- Real-world backend engineering

---

## Status

Current Phase:

```text
Resume Ingestion      ✅
Retrieval Engine      ✅
Interview State       ✅
Mediator Layer        ✅
Question Generation   ✅
Follow-up Logic       🚧
Evaluation Engine     🚧
Production Deploy     🚧
```

---

## Author

Tushar Jain

Building systems, breaking systems, and learning from both.
