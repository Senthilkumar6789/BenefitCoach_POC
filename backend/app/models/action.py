"""Models for the /action endpoint."""
from pydantic import BaseModel
from typing import Any, Optional
from enum import Enum


class ActionType(str, Enum):
    add_dependent = "add_dependent"
    upload_document = "upload_document"
    update_contribution = "update_contribution"


class ActionRequest(BaseModel):
    user_id: str
    action: ActionType
    payload: dict[str, Any] = {}


class ActionResponse(BaseModel):
    action_taken: str
    status: str = "success"
    details: Optional[dict[str, Any]] = None
