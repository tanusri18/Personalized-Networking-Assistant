# Personalized Networking Assistant

An AI-powered web application that generates tailored conversation starters, provides quick fact-checking using Wikipedia, and lets users review their conversation history.

## Features

- Extracts themes from event descriptions using DistilBERT
- Generates context-aware networking prompts with GPT-2
- Provides quick fact verification using the Wikipedia API
- Stores conversation history and user feedback
- Built with FastAPI backend and Streamlit frontend

## Quick Start

1. Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the backend API:

```bash
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

4. Run the Streamlit frontend in a separate terminal:

```bash
streamlit run frontend/streamlit_app.py
```

5. Open the Streamlit app in your browser at:

```text
http://localhost:8501
```

## Environment

- `API_BASE`: optional backend base URL for Streamlit (default: `http://localhost:8000/api`)

## Tests

Run unit tests with:

```bash
pytest
```
