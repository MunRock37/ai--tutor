# AI Tutor + Evaluator

A Mini AI Tutor + Evaluator system demonstrating:
- RAG (Retrieval-Augmented Generation) with a vector database.
- Multi-Agent orchestration (Tutor + Evaluator + Orchestrator) using LangGraph.
- Prompt Engineering (few-shot, JSON output).
- Human-in-the-Loop (HIL) review flow.

## Architecture Diagram

```
Student -> /ask -> [Retriever -> FAISS] -> [Tutor Agent] -> Response
Student -> /answer -> [Evaluator Agent] -> Score + Feedback
Human  -> /review -> [HIL Override] -> Final Output
```

## Tech Stack
- **FastAPI**: Backend framework for modern, fast APIs.
- **Google Gemini 2.5 Flash**: LLM powering the AI Tutor and Evaluator, using `langchain-google-genai` integration.
- **FAISS**: Local, lightweight vector storage. Perfect for demo and local deployments without cloud infrastructure dependencies, while cosine similarity handles accurate local vector searches.
- **LangGraph**: Used as the orchestrator to ensure explicit state machine chaining and easier extensibility over simple agent function calls.
- **SQLite / SQLModel**: Zero-configuration db that tracks session history securely with a full audit trail comparing AI versus human review decisions.
- **Pydantic**: Robust I/O validation and structured representation. Structured JSON format is used heavily across LLM queries to eliminate parsing failures.

## Setup Instructions

These instructions include commands for both **Windows** and **Linux / macOS**.

1. Clone or copy the repository project folder.
2. Create and activate a pristine Python virtual environment:
   * **Windows**:
     ```powershell
     python -m venv env
     # If you get an Execution_Policies error, run this line first:
     Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
     .\env\Scripts\activate
     ```
     *(Alternatively, if using normal Command Prompt (cmd), just run: `.\env\Scripts\activate.bat`)*
   * **Linux / macOS**:
     ```bash
     python3 -m venv env
     source env/bin/activate
     ```
3. Install the application requirements natively:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and assign your `GOOGLE_API_KEY`:
   * **Linux / macOS / Windows bash**: `cp .env.example .env`
5. Run the RAG Index ingestion to build the offline FAISS Vector schema:
   ```bash
   python -m rag.ingest
   ```
6. Start the FastAPI Server instance dynamically:
   ```bash
   uvicorn main:app --reload
   ```

## API Reference

### POST `/api/v1/ask`
Trigger asking the AI tutor a question.
```json
// Request
{ "question": "What is Newton's First Law of Motion?" }

// Response
{
  "session_id": "89b9087c...",
  "question": "What is Newton's First Law of Motion?",
  "ai_answer": "An object at rest stays at rest...",
  "sources": ["newton_laws.txt"]
}
```

### POST `/api/v1/answer`
Submit a student response to evaluate.
```json
// Request
{
  "session_id": "89b9087c...",
  "student_answer": "Things keep moving unless stopped."
}

// Response
{
  "session_id": "89b9087c...",
  "student_answer": "Things keep moving unless stopped.",
  "ai_score": 55,
  "ai_grade": "D",
  "ai_feedback": "Partially correct. Misses the motion aspect...",
  "strengths": [],
  "improvements": [],
  "status": "awaiting_review"
}
```

### POST `/api/v1/review`
Accept or Override AI's Evaluation (HIL - Human-In-The-Loop Flow).

**Accept (`override=false`):**
```bash
curl -X POST http://localhost:8000/api/v1/review \
  -H "Content-Type: application/json" \
  -d '{"session_id": "SESSION_ID", "reviewer_id": "teacher_01", "override": false}'
```

**Override (`override=true`):**
```bash
curl -X POST http://localhost:8000/api/v1/review \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "SESSION_ID", 
    "reviewer_id": "teacher_01", 
    "override": true, 
    "human_score": 80, 
    "human_feedback": "Good attempt, partially correct."
  }'
```
