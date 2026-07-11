from pydantic import BaseModel, Field
from typing import List, Optional


class GenerateRequest(BaseModel):
    description: str
    interests: List[str] = []
    num_starters: int = 3


class FeedbackRequest(BaseModel):
    entry_id: int
    feedback: str = Field(..., pattern="^(up|down)$")


class HistoryCreateRequest(BaseModel):
    description: str
    interests: List[str] = []
    suggestions: List[str] = []


class HistoryEntry(BaseModel):
    id: int
    created_at: str
    description: str
    interests: List[str]
    suggestions: List[str]
    feedback: Optional[str] = None
