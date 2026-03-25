"""Feedback model for thumbs-up / thumbs-down on responses."""
from pydantic import BaseModel
from typing import Literal, Optional


class FeedbackRequest(BaseModel):
    session_id: str
    user_id: str
    query: str
    response: str
    rating: Literal["up", "down"]
    comment: Optional[str] = None


class FeedbackRecord(FeedbackRequest):
    timestamp: str
