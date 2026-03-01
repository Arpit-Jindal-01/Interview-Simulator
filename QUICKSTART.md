# Quick Start Guide

## 1. Setup (First Time Only)

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

## 2. Run the Server

```bash
# Make sure you're in backend directory with venv activated
python -m app.main
```

Server will start at: http://localhost:8000
API Docs: http://localhost:8000/docs

## 3. Test the API

In a new terminal:

```bash
# From project root
python test_api.py
```

Or visit http://localhost:8000/docs for interactive testing.

## 4. Example Request

```python
import requests

# Generate question
response = requests.post(
    "http://localhost:8000/api/v1/generate-question",
    json={"role": "ml_engineer", "difficulty": "medium"}
)
print(response.json())
```

## Troubleshooting

**Can't connect to API?**
- Ensure server is running in backend directory
- Check it's on http://localhost:8000

**Import errors?**
- Activate virtual environment: `source venv/bin/activate`
- Reinstall: `pip install -r requirements.txt`

**Claude API errors?**
- Check ANTHROPIC_API_KEY in .env file
- Verify API key at https://console.anthropic.com/

---

For detailed documentation, see [README.md](README.md)
