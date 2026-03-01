# AI Interview Simulator with Intelligent Scoring and Feedback Engine

🎯 **An AI-powered system that simulates technical interviews and provides measurable, explainable scores with structured feedback.**

---

## 📌 Overview

Most interview prep platforms only provide questions and generic feedback. This system goes beyond by:

- ✅ Asking role-based technical questions
- ✅ Evaluating answers using multiple AI signals
- ✅ Calculating transparent, explainable scores
- ✅ Generating structured improvement feedback
- ✅ Analyzing both technical accuracy and communication quality

---

## 🏗️ System Architecture

### Evaluation Pipeline

```
User Answer → Multiple Evaluation Signals → Combined Score → Structured Feedback
```

### Scoring Components

1. **Semantic Similarity (40%)** - Embedding-based conceptual understanding
2. **Keyword Coverage (30%)** - Coverage of essential concepts
3. **Technical Accuracy (20%)** - LLM-based correctness evaluation
4. **Clarity (10%)** - Communication quality assessment

### Final Score Formula

```
Final Score = (0.4 × Embedding) + (0.3 × Keyword) + (0.2 × Technical/10) + (0.1 × Clarity/10)
```

---

## 🚀 Tech Stack

- **Backend:** Python, FastAPI
- **AI/ML:** 
  - SentenceTransformers (`all-MiniLM-L6-v2`) for embeddings
  - Claude Sonnet 4 for structured evaluation
  - NumPy for numerical operations
- **API:** RESTful API with automatic documentation (Swagger/OpenAPI)

---

## 📁 Project Structure

```
backend/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── routers/
│   │   └── interview.py        # API endpoints
│   ├── services/
│   │   ├── embeddings.py       # Semantic similarity computation
│   │   ├── scoring.py          # Final scoring logic
│   │   ├── claude_eval.py      # Claude-based evaluation
│   │   └── question_service.py # Question bank management
│   └── models/
│       └── schemas.py          # Pydantic data models
├── requirements.txt            # Python dependencies
└── .env.example               # Environment variables template
```

---

## 🛠️ Setup Instructions

### 1. Prerequisites

- Python 3.10 or higher
- Anthropic API key (for Claude)

### 2. Installation

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API key
# ANTHROPIC_API_KEY=your_key_here
```

### 4. Run the Server

```bash
# From backend directory
python -m app.main

# Or using uvicorn directly
uvicorn app.main:app --reload --port 8000
```

The API will be available at: `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

---

## 📡 API Endpoints

### 1. Generate Question

**POST** `/api/v1/generate-question`

Generate an interview question based on role and difficulty.

**Request:**
```json
{
  "role": "ml_engineer",
  "difficulty": "medium"
}
```

**Response:**
```json
{
  "question": "Explain gradient descent and its limitations.",
  "ideal_answer": "Gradient descent is an iterative optimization algorithm...",
  "keywords": ["optimization", "cost function", "learning rate", "gradient"],
  "question_id": "ml_engineer_medium_1234"
}
```

### 2. Evaluate Answer

**POST** `/api/v1/evaluate-answer`

Evaluate a user's answer with comprehensive scoring.

**Request:**
```json
{
  "role": "ml_engineer",
  "question": "Explain gradient descent and its limitations.",
  "ideal_answer": "Gradient descent is an iterative optimization...",
  "user_answer": "Gradient descent is used to minimize cost functions...",
  "keywords": ["optimization", "cost function", "learning rate"]
}
```

**Response:**
```json
{
  "final_score": 78.3,
  "embedding_score": 0.82,
  "keyword_score": 0.75,
  "technical_accuracy": 8.0,
  "depth": 7.5,
  "clarity": 7.0,
  "missing_concepts": ["local minima", "convergence criteria"],
  "improvements": [
    "Add discussion of learning rate selection",
    "Mention challenges with saddle points"
  ],
  "detailed_breakdown": {
    "components": {...}
  }
}
```

### 3. Health Check

**GET** `/api/v1/health`

Check API status.

---

## 🎯 Supported Roles

- `ml_engineer` - Machine Learning Engineer
- `software_engineer` - Software Engineer
- `data_scientist` - Data Scientist
- `backend_engineer` - Backend Engineer
- `frontend_engineer` - Frontend Engineer

## 📊 Difficulty Levels

- `easy` - Fundamental concepts
- `medium` - Intermediate technical depth
- `hard` - Advanced topics and system design

---

## 🧪 Testing the API

### Using cURL

```bash
# Generate a question
curl -X POST "http://localhost:8000/api/v1/generate-question" \
  -H "Content-Type: application/json" \
  -d '{"role": "ml_engineer", "difficulty": "medium"}'

# Evaluate an answer
curl -X POST "http://localhost:8000/api/v1/evaluate-answer" \
  -H "Content-Type: application/json" \
  -d '{
    "role": "ml_engineer",
    "question": "What is overfitting?",
    "ideal_answer": "Overfitting occurs when a model learns training data too well...",
    "user_answer": "Overfitting is when the model performs well on training but not test data...",
    "keywords": ["training data", "generalization", "validation"]
  }'
```

### Using Python

```python
import requests

# Generate question
response = requests.post(
    "http://localhost:8000/api/v1/generate-question",
    json={"role": "ml_engineer", "difficulty": "medium"}
)
print(response.json())

# Evaluate answer
response = requests.post(
    "http://localhost:8000/api/v1/evaluate-answer",
    json={
        "role": "ml_engineer",
        "question": "What is gradient descent?",
        "ideal_answer": "Gradient descent is an optimization algorithm...",
        "user_answer": "It minimizes the loss function by updating weights...",
        "keywords": ["optimization", "loss", "weights", "gradient"]
    }
)
print(response.json())
```

---

## 🔧 Core Modules Explained

### 1. Embeddings Service (`embeddings.py`)

- Converts text to vector representations using SentenceTransformers
- Computes cosine similarity between ideal and user answers
- Provides semantic understanding beyond keyword matching

**Key Method:**
```python
similarity, emb1, emb2 = embedding_service.compute_semantic_similarity(
    ideal_answer, user_answer
)
```

### 2. Question Service (`question_service.py`)

- Manages structured question bank
- Provides role-based and difficulty-filtered questions
- Includes ideal answers and important keywords

### 3. Claude Evaluation Service (`claude_eval.py`)

- Uses Claude Sonnet 4 for deep qualitative analysis
- Returns structured JSON evaluation (not free-form text)
- Scores: technical accuracy, depth, clarity (0-10 scale)
- Provides missing concepts and improvement suggestions

### 4. Scoring Service (`scoring.py`)

- Calculates keyword coverage score
- Combines all signals using weighted formula
- Generates detailed breakdowns and performance levels

---

## 📈 Scoring Methodology

### Component Breakdown

| Component | Weight | Range | Purpose |
|-----------|--------|-------|---------|
| Embedding Score | 40% | 0-1 | Semantic similarity |
| Keyword Score | 30% | 0-1 | Concept coverage |
| Technical Accuracy | 20% | 0-10 | Correctness |
| Clarity | 10% | 0-10 | Communication |

### Performance Levels

- **90-100%**: Excellent
- **80-89%**: Very Good
- **70-79%**: Good
- **60-69%**: Fair
- **50-59%**: Needs Improvement
- **<50%**: Poor

---

## 🔮 Future Enhancements

### Phase 2: Voice Module (Optional)

- Speech-to-text using Whisper
- Communication metrics:
  - Filler word frequency
  - Words per minute
  - Pause duration analysis
  - Repetition detection
- Combined scoring: `(0.7 × Technical) + (0.3 × Communication)`

### Phase 3: Advanced Features

- User authentication and progress tracking
- Custom question creation
- Interview sessions with multiple questions
- Comparative analysis and benchmarking
- React-based frontend interface

---

## 🐛 Troubleshooting

### Common Issues

**1. Embedding model fails to load**
```bash
# Solution: Ensure you have enough RAM (min 2GB)
# Try restarting with:
python -m app.main
```

**2. Claude API errors**
```bash
# Check your API key in .env
# Verify API quota at console.anthropic.com
```

**3. Import errors**
```bash
# Ensure you're in the backend directory
# Reinstall dependencies:
pip install -r requirements.txt --force-reinstall
```

---

## 📝 Adding New Questions

Edit `backend/app/services/question_service.py`:

```python
{
    "question": "Your new question?",
    "ideal_answer": "Comprehensive ideal answer...",
    "keywords": ["key1", "key2", "key3"]
}
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

---

## 📄 License

This project is for educational purposes. Modify and distribute as needed.

---

## 🙏 Acknowledgments

- **SentenceTransformers** for efficient text embeddings
- **Anthropic Claude** for structured AI evaluation
- **FastAPI** for modern API development

---

## 📧 Support

For questions or issues, please create an issue in the repository.

---

**Built with ❤️ for better interview preparation**
