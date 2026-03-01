# System Architecture Documentation

## 📐 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT / USER                            │
│                    (API Requests via HTTP)                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Application                         │
│                    (app/main.py + routers)                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
             ┌───────────────┼───────────────┐
             │               │               │
             ▼               ▼               ▼
    ┌──────────────┐ ┌─────────────┐ ┌────────────────┐
    │   Question   │ │ Evaluation  │ │   Scoring      │
    │   Service    │ │   Pipeline  │ │   Service      │
    └──────────────┘ └─────────────┘ └────────────────┘
                             │
             ┌───────────────┼───────────────┐
             │               │               │
             ▼               ▼               ▼
    ┌──────────────┐ ┌─────────────┐ ┌────────────────┐
    │  Embeddings  │ │   Claude    │ │   Keyword      │
    │   (ST-MN)    │ │   Sonnet    │ │   Matcher      │
    └──────────────┘ └─────────────┘ └────────────────┘
```

## 🔄 Request Flow

### 1. Question Generation Flow

```
User Request
    ↓
[POST /api/v1/generate-question]
    ↓
Question Service
    ↓
Question Bank (In-Memory)
    ↓
Random Selection + Filtering
    ↓
Response: {question, ideal_answer, keywords}
```

### 2. Answer Evaluation Flow

```
User Submits Answer
    ↓
[POST /api/v1/evaluate-answer]
    ↓
┌─────────────────────────────────────────┐
│         Parallel Evaluation             │
│  ┌────────────────────────────────┐    │
│  │  1. Embedding Service          │    │
│  │     • Generate embeddings      │    │
│  │     • Compute cosine similarity│    │
│  │     Output: 0-1 score          │    │
│  └────────────────────────────────┘    │
│                                         │
│  ┌────────────────────────────────┐    │
│  │  2. Keyword Service            │    │
│  │     • Extract keywords         │    │
│  │     • Pattern matching         │    │
│  │     Output: 0-1 coverage       │    │
│  └────────────────────────────────┘    │
│                                         │
│  ┌────────────────────────────────┐    │
│  │  3. Claude Evaluation          │    │
│  │     • Structured prompt        │    │
│  │     • JSON response parsing    │    │
│  │     Output: scores + feedback  │    │
│  └────────────────────────────────┘    │
└─────────────────────────────────────────┘
    ↓
Scoring Service (Weighted Combination)
    ↓
Final Score = (0.4×E + 0.3×K + 0.2×T + 0.1×C) × 100
    ↓
Response: {scores, feedback, breakdown}
```

## 🧩 Component Details

### 1. FastAPI Application Layer

**File:** `backend/app/main.py`

**Responsibilities:**
- HTTP server initialization
- CORS configuration
- Router registration
- Lifespan event management (startup/shutdown)
- Embedding model loading on startup

**Key Features:**
- Async request handling
- Automatic API documentation (Swagger UI)
- Request validation via Pydantic
- Error handling middleware

---

### 2. API Router Layer

**File:** `backend/app/routers/interview.py`

**Endpoints:**

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/generate-question` | POST | Generate role-based question |
| `/api/v1/evaluate-answer` | POST | Evaluate user answer |
| `/api/v1/health` | GET | Health check |

**Request Flow:**
1. Validate incoming request (Pydantic)
2. Call appropriate service(s)
3. Aggregate results
4. Format response
5. Handle errors gracefully

---

### 3. Question Service

**File:** `backend/app/services/question_service.py`

**Data Structure:**
```python
QUESTION_BANK = {
    RoleType: {
        DifficultyLevel: [
            {
                "question": str,
                "ideal_answer": str,
                "keywords": List[str]
            }
        ]
    }
}
```

**Features:**
- Structured question bank
- Role-based filtering
- Difficulty-based filtering
- Random selection
- Unique question ID generation

**Supported Roles:**
- ML Engineer
- Software Engineer
- Data Scientist
- Backend Engineer
- Frontend Engineer

---

### 4. Embedding Service

**File:** `backend/app/services/embeddings.py`

**Model:** SentenceTransformers `all-MiniLM-L6-v2`

**Key Methods:**

```python
get_embedding(text) → ndarray
    # Converts text to 384-dimensional vector

cosine_similarity(vec1, vec2) → float
    # Computes similarity: (A·B) / (||A|| × ||B||)
    # Range: 0.0 to 1.0

compute_semantic_similarity(text1, text2) → (float, ndarray, ndarray)
    # End-to-end similarity computation
```

**Performance:**
- Model size: ~80MB
- Embedding generation: ~50ms per text
- Memory requirement: ~200MB

**Advantages:**
- Captures semantic meaning beyond keywords
- Handles paraphrasing and synonyms
- Language-agnostic conceptual understanding

---

### 5. Claude Evaluation Service

**File:** `backend/app/services/claude_eval.py`

**Model:** Claude Sonnet 4 (claude-sonnet-4-20250514)

**Evaluation Categories:**

| Category | Range | Weight in Final Score |
|----------|-------|----------------------|
| Technical Accuracy | 0-10 | 20% |
| Depth | 0-10 | Informational |
| Clarity | 0-10 | 10% |

**Structured Output:**
```json
{
  "technical_accuracy": 8.5,
  "depth": 7.0,
  "clarity": 9.0,
  "missing_concepts": ["concept1", "concept2"],
  "improvement_suggestions": ["suggestion1", "suggestion2"]
}
```

**Prompt Engineering:**
- Zero-shot structured generation
- JSON-enforced output format
- Detailed scoring rubrics
- Temperature: 0.3 (consistency)

**Error Handling:**
- JSON parsing validation
- Fallback default scores
- API retry logic (future enhancement)

---

### 6. Scoring Service

**File:** `backend/app/services/scoring.py`

**Final Score Formula:**

```
Final Score = Σ(Component × Weight) × 100

Components:
  • Embedding Score    (0-1) × 0.4 = 40%
  • Keyword Score      (0-1) × 0.3 = 30%
  • Technical Score    (0-1) × 0.2 = 20%
  • Clarity Score      (0-1) × 0.1 = 10%
                              ─────
                              100%
```

**Keyword Matching:**
- Case-insensitive
- Word boundary detection (regex)
- Partial phrase matching
- Coverage calculation: matched/total

**Performance Levels:**

| Score Range | Level |
|-------------|-------|
| 90-100 | Excellent |
| 80-89 | Very Good |
| 70-79 | Good |
| 60-69 | Fair |
| 50-59 | Needs Improvement |
| 0-49 | Poor |

---

## 🔐 Data Models

**File:** `backend/app/models/schemas.py`

### Request Models

**QuestionRequest:**
```python
{
    "role": RoleType,           # Enum: ml_engineer, software_engineer, etc.
    "difficulty": DifficultyLevel  # Enum: easy, medium, hard
}
```

**EvaluationRequest:**
```python
{
    "role": RoleType,
    "question": str,
    "ideal_answer": str,
    "user_answer": str,
    "keywords": Optional[List[str]]
}
```

### Response Models

**QuestionResponse:**
```python
{
    "question": str,
    "ideal_answer": str,
    "keywords": List[str],
    "question_id": str
}
```

**EvaluationResponse:**
```python
{
    "final_score": float,        # 0-100
    "embedding_score": float,    # 0-1
    "keyword_score": float,      # 0-1
    "technical_accuracy": float, # 0-10
    "depth": float,              # 0-10
    "clarity": float,            # 0-10
    "missing_concepts": List[str],
    "improvements": List[str],
    "detailed_breakdown": dict
}
```

---

## 📊 Performance Characteristics

### Latency Breakdown (Typical Request)

| Stage | Time | Percentage |
|-------|------|-----------|
| Embedding Generation | ~100ms | 5% |
| Claude API Call | ~1500ms | 75% |
| Keyword Matching | ~10ms | 0.5% |
| Scoring Calculation | ~5ms | 0.25% |
| Network/Overhead | ~400ms | 20% |
| **Total** | **~2000ms** | **100%** |

### Optimization Opportunities

1. **Caching:**
   - Cache embeddings for ideal answers
   - Cache frequent question-answer pairs

2. **Batching:**
   - Batch multiple evaluations in single Claude call
   - Use Claude's batch API for large volumes

3. **Async Processing:**
   - Run embedding and Claude calls in parallel
   - Background job queue for non-real-time evaluations

---

## 🔄 Future Architecture Enhancements

### Phase 2: Voice Module

```
Audio Input
    ↓
Whisper (Speech-to-Text)
    ↓
Text Answer
    ↓
    ├─> Technical Evaluation (existing pipeline)
    │
    └─> Communication Analysis
            ├─ Filler Word Detection
            ├─ Words Per Minute
            ├─ Pause Analysis
            └─ Repetition Detection
    ↓
Combined Score:
  (0.7 × Technical) + (0.3 × Communication)
```

### Phase 3: Database Integration

```
Current: In-Memory Question Bank
Future: PostgreSQL/MongoDB

Benefits:
  • Persistent storage
  • User accounts & history
  • Question versioning
  • Analytics & insights
  • A/B testing capabilities
```

### Phase 4: ML Model Enhancement

```
Current: Fixed scoring weights
Future: Learned weights

Approach:
  • Collect expert-labeled evaluation data
  • Train regression model for score prediction
  • Use SHAP for explainability
  • Personalized feedback generation
```

---

## 🛡️ Security Considerations

1. **API Key Protection:**
   - Never commit `.env` file
   - Use environment variables
   - Rotate keys periodically

2. **Rate Limiting:**
   - Implement per-user rate limits
   - Protect against API abuse
   - Cost control for Claude API

3. **Input Validation:**
   - Pydantic models enforce types
   - Sanitize user inputs
   - Limit text length (prevent token overflow)

4. **CORS Configuration:**
   - Restrict origins in production
   - Configure appropriate headers

---

## 📈 Monitoring & Observability

### Key Metrics to Track

1. **Performance:**
   - Request latency (p50, p95, p99)
   - Claude API response time
   - Embedding generation time

2. **Usage:**
   - Requests per minute
   - Questions generated by role/difficulty
   - Evaluation success rate

3. **Quality:**
   - Average scores by role
   - Score distribution
   - Claude API error rate

4. **Costs:**
   - Claude API token usage
   - Requests per API key
   - Cost per evaluation

### Recommended Tools

- **Logging:** structlog, loguru
- **Metrics:** Prometheus + Grafana
- **Tracing:** OpenTelemetry
- **Alerting:** PagerDuty, Opsgenie

---

## 🔧 Configuration Management

### Environment Variables

| Variable | Required | Default | Purpose |
|----------|----------|---------|---------|
| ANTHROPIC_API_KEY | Yes | - | Claude API access |
| PORT | No | 8000 | Server port |
| HOST | No | 0.0.0.0 | Server host |
| EMBEDDING_MODEL | No | all-MiniLM-L6-v2 | Model name |
| CLAUDE_MODEL | No | claude-sonnet-4-20250514 | Claude version |

### Scoring Weights

Weights can be customized in `backend/app/services/scoring.py`:

```python
WEIGHTS = {
    "embedding": 0.4,
    "keyword": 0.3,
    "technical": 0.2,
    "clarity": 0.1
}
```

---

## 📚 API Documentation

Interactive documentation available at:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

**Last Updated:** March 2026
