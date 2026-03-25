"""POST /chat — main conversational endpoint."""
from fastapi import APIRouter, HTTPException
from app.models.chat import ChatRequest, ChatResponse
from app.services.chat_service import process_chat

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    """
    Send a message as an employee and receive a personalised benefits response.
    
    Authentication options:
    1. Provide user_id directly (for testing)
    2. Provide session_token from /auth/login (recommended)
    """
    # Resolve user_id from token if provided
    if req.session_token and not req.user_id:
        from app.routes.auth import _tokens
        req.user_id = _tokens.get(req.session_token)
        if not req.user_id:
            raise HTTPException(status_code=401, detail="Invalid or expired session token")
    
    if not req.user_id:
        raise HTTPException(
            status_code=400, 
            detail="Either user_id or session_token must be provided"
        )
    
    return await process_chat(req)
