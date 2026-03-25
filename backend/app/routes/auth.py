"""POST /auth/login — simple authentication for POC."""
import uuid
from fastapi import APIRouter, HTTPException
from app.models.auth import LoginRequest, LoginResponse
from app.utils.data_loader import get_data_store

router = APIRouter(prefix="/auth", tags=["Auth"])

# In-memory token store for POC (replace with JWT in production)
# Maps session_token -> employee_id (which we call user_id in the API)
_tokens: dict[str, str] = {}  # token -> employee_id


@router.post("/login", response_model=LoginResponse)
def login(req: LoginRequest) -> LoginResponse:
    """
    Simple login by email. Returns user info and a session token.
    For POC only - no password required.
    
    Note: user_id in the response is the employee_id (e.g., "E1001").
    Throughout the API, user_id and employee_id are the same thing.
    """
    store = get_data_store()
    
    # Find employee by email
    employee = None
    for emp in store.employees.values():
        if emp.email.lower() == req.email.lower():
            employee = emp
            break
    
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    # Generate simple token and map it to employee_id
    token = f"tok_{uuid.uuid4().hex}"
    _tokens[token] = employee.employee_id  # user_id = employee_id
    
    return LoginResponse(
        user_id=employee.employee_id,  # user_id = employee_id (e.g., "E1001")
        name=employee.name,
        email=employee.email,
        session_token=token,
    )


@router.get("/validate/{token}")
def validate_token(token: str) -> dict:
    """Validate a session token and return user_id."""
    user_id = _tokens.get(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return {"user_id": user_id, "valid": True}


@router.post("/logout")
def logout(token: str) -> dict:
    """Invalidate a session token."""
    if token in _tokens:
        del _tokens[token]
    return {"status": "logged out"}
