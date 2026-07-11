from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .schemas import FeedbackRequest, GenerateRequest, HistoryCreateRequest
from .services import extract_themes, fact_check, generate_starters
from .storage import HistoryStorage

app = FastAPI(
    title="Personalized Networking Assistant API",
    description="Backend API for tailored networking prompt generation, fact checking, and history tracking.",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

history_storage = HistoryStorage()


@app.get("/")
def read_root():
    return {"message": "Personalized Networking Assistant API is running."}


@app.get("/api/themes")
def get_themes(description: str, interests: str = ""):
    interest_list = [item.strip() for item in interests.split(",") if item.strip()]
    return {"themes": extract_themes(description, interest_list)}


@app.post("/api/generate")
def generate_text(request: GenerateRequest):
    themes = extract_themes(request.description, request.interests)
    suggestions = generate_starters(request.description, request.interests, request.num_starters)
    history_entry = history_storage.add_entry(request.description, request.interests, suggestions)
    return {"themes": themes, "suggestions": suggestions, "history_entry": history_entry}


@app.get("/api/factcheck")
def get_factcheck(query: str):
    try:
        result = fact_check(query)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return result


@app.get("/api/history")
def list_history():
    entries = history_storage.list_entries()
    return {"history": entries}


@app.post("/api/history")
def add_history_entry(request: HistoryCreateRequest):
    entry = history_storage.add_entry(request.description, request.interests, request.suggestions)
    return {"entry": entry}


@app.post("/api/feedback")
def add_feedback(request: FeedbackRequest):
    updated = history_storage.update_feedback(request.entry_id, request.feedback)
    if updated is None:
        raise HTTPException(status_code=404, detail="History entry not found")
    return {"entry": updated}
