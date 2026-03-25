# Benefit Coach — AI-Powered Benefits Assistant (POC)

## Project Structure

```
backend/
├── app/
│   ├── main.py               # FastAPI app, middleware, lifespan
│   ├── config.py             # Settings from .env
│   ├── models/
│   │   ├── chat.py           # ChatRequest / ChatResponse / Intent
│   │   ├── employee.py       # Employee, UserContext, Enrollment, etc.
│   │   ├── action.py         # ActionRequest / ActionResponse
│   │   └── feedback.py       # FeedbackRequest / FeedbackRecord
│   ├── routes/
│   │   ├── chat.py           # POST /chat
│   │   ├── action.py         # POST /action
│   │   ├── employee.py       # GET  /employee/{id}
│   │   ├── plans.py          # GET  /plans
│   │   ├── feedback.py       # POST /feedback
│   │   └── documents.py      # POST /documents/upload
│   ├── services/
│   │   ├── llm_provider.py   # Pluggable LLM (OpenAI default)
│   │   ├── intent_classifier.py
│   │   ├── knowledge_base.py # Qdrant RAG (required)
│   │   ├── chat_service.py   # Main orchestration
│   │   ├── guardrails.py     # Blocks medical/legal/financial advice
│   │   ├── escalation.py     # Generates handoff summary
│   │   ├── action_handler.py # add_dependent, upload_doc, update_contribution
│   │   ├── document_service.py # PDF/file text extraction
│   │   └── feedback_store.py
│   └── utils/
│       ├── data_loader.py    # Loads all JSON files at startup
│       ├── session_store.py  # In-memory or Redis session/history
│       └── prompt_builder.py # Builds LLM prompts
data/                         # JSON data files (already present)
```

---

## Quick Start

### 1. Prerequisites

- Python 3.11+
- Qdrant Cloud account (or local Docker instance)
- OpenAI API key

### 2. Setup Qdrant Cloud

Create a cluster at https://cloud.qdrant.io/ and note your:
- Cluster URL (e.g., `https://xyz-example.eu-central.aws.cloud.qdrant.io:6333`)
- API Key

Alternatively, for local development:
```bash
docker run -p 6333:6333 qdrant/qdrant
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp backend/.env.example .env
# Edit .env and set:
#   OPENAI_API_KEY=sk-...
#   QDRANT_URL=https://your-cluster.cloud.qdrant.io:6333
#   QDRANT_API_KEY=your-qdrant-api-key
```

### 5. Run the server

```bash
python backend/run.py
```

API docs available at: http://localhost:8000/docs

---

## API Reference

### Important Note on user_id
Throughout the API, `user_id` and `employee_id` are the same thing (e.g., "E1001", "E1002"). When you login, you receive a `user_id` which is actually the employee's ID from the HR system.

### Authentication Flow (Recommended)

**1. POST /auth/login**
```json
{
  "email": "rahul.sharma@acme.com"
}
```
Response:
```json
{
  "user_id": "E1001",
  "name": "Rahul Sharma",
  "email": "rahul.sharma@acme.com",
  "session_token": "tok_abc123..."
}
```

**2. POST /chat** (using session_token)
```json
{
  "session_token": "tok_abc123...",
  "message": "What is my deductible this year?"
}
```

### Alternative: Direct user_id (for testing)

**POST /chat** (with user_id directly)
```json
{
  "user_id": "E1001",
  "message": "What is my deductible this year?",
  "session_id": null
}
```

### Conversational Actions

The `/chat` endpoint handles all intents including actions. When the user says something like:
- "I want to add my newborn as a dependent"
- "Update my HSA contribution to $5000"
- "I need to upload my marriage certificate"

The system will:
1. Detect the `action` intent
2. Extract parameters from the conversation
3. Execute the action automatically
4. Confirm completion in the response

### POST /action (Optional - for direct/programmatic use)
```json
{
  "user_id": "E1001",
  "action": "add_dependent",
  "payload": { "name": "New Baby", "relationship": "Child", "age": 0 }
}
```

**Note:** This endpoint is optional. Actions can be performed conversationally through `/chat`. Use `/action` for:
- Direct form submissions from frontend
- Batch operations
- Testing/debugging

### GET /employee/{id}
Returns full user context: enrollments, dependents, accounts, claims.

### GET /plans
Returns all benefit plans.

### POST /feedback
```json
{
  "session_id": "E1001-abc123",
  "user_id": "E1001",
  "query": "What is my deductible?",
  "response": "Your deductible is...",
  "rating": "up"
}
```

### POST /documents/upload
Multipart form: `employee_id`, `document_name`, `file`.

---

## Intent Types

| Intent | Trigger |
|---|---|
| `benefits_qa` | General plan questions |
| `personal_benefits` | "My" enrollment / coverage |
| `life_event` | Marriage, new baby, etc. |
| `document_upload` | Submitting documents |
| `action` | Add dependent, change contribution |
| `escalation` | "Talk to HR", "speak to a human" |
| `out_of_scope` | Medical / legal / financial advice |

---

## Notes

- Qdrant is required — the app will fail to start if Qdrant is not accessible.
- Supports both Qdrant Cloud (with API key) and local Qdrant (Docker).
- Redis is optional — defaults to in-memory session store.
- Session history is kept for the last 6 turns per conversation.
- All data mutations are in-memory only (POC — no persistence on restart).
