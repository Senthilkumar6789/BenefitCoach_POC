"""
Pydantic models for chat request / response contracts.
"""
from pydantic import BaseModel, Field
from typing import Any, Optional
from enum import Enum


class Intent(str, Enum):
    benefits_qa = "benefits_qa"
    personal_benefits = "personal_benefits"
    life_event = "life_event"
    document_upload = "document_upload"
    action = "action"
    escalation = "escalation"
    out_of_scope = "out_of_scope"


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    user_id: Optional[str] = Field(None, description="Employee ID, e.g. E1001")
    session_token: Optional[str] = Field(None, description="Session token from /auth/login")
    session_id: Optional[str] = None   # auto-created if omitted


class ActionInfo(BaseModel):
    action_taken: str
    status: str = "success"
    details: Optional[dict[str, Any]] = None


class ChatResponse(BaseModel):
    session_id: str
    user_id: str
    intent: Intent
    response: str
    actions: Optional[ActionInfo] = None
    escalated: bool = False
    escalation_summary: Optional[str] = None
