"""GET /employee/{id} — retrieve employee profile and context."""
from fastapi import APIRouter, HTTPException
from app.models.employee import UserContext
from app.utils.data_loader import get_data_store

router = APIRouter(prefix="/employee", tags=["Employee"])


@router.get("/{employee_id}", response_model=UserContext)
def get_employee(employee_id: str) -> UserContext:
    """Return the full user context for an employee (enrollments, dependents, accounts, claims)."""
    store = get_data_store()
    ctx = store.get_user_context(employee_id)
    if not ctx:
        raise HTTPException(status_code=404, detail=f"Employee {employee_id} not found")
    return ctx
