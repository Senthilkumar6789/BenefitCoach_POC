"""Authentication models for POC."""
from pydantic import BaseModel


class LoginRequest(BaseModel):
    email: str


class LoginResponse(BaseModel):
    user_id: str  # This is the employee_id (e.g., "E1001")
    name: str
    email: str
    session_token: str  # Simple token for POC
