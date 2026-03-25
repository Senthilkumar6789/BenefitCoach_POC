"""GET /plans — list all benefit plans."""
from fastapi import APIRouter, HTTPException
from app.utils.data_loader import get_data_store

router = APIRouter(prefix="/plans", tags=["Plans"])


@router.get("")
def list_plans() -> list[dict]:
    """Return all available benefit plans (insurance products)."""
    return get_data_store().get_all_plans()


@router.get("/{plan_id}")
def get_plan(plan_id: str) -> dict:
    """Return a single plan by ID."""
    plan = get_data_store().get_plan_by_id(plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail=f"Plan {plan_id} not found")
    return plan


@router.get("/programs/all")
def list_point_solutions() -> list[dict]:
    """Return all point solution programs (EAP, wellness, etc.)."""
    return get_data_store().get_all_point_solutions()


@router.get("/programs/{program_id}")
def get_point_solution(program_id: str) -> dict:
    """Return a single point solution program by ID."""
    program = get_data_store().get_point_solution_by_id(program_id)
    if not program:
        raise HTTPException(status_code=404, detail=f"Program {program_id} not found")
    return program
