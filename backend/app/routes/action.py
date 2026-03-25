"""POST /action — perform a benefit action (add dependent, upload doc, etc.)."""
from fastapi import APIRouter
from app.models.action import ActionRequest, ActionResponse
from app.services.action_handler import handle_action

router = APIRouter(prefix="/action", tags=["Actions"])


@router.post("", response_model=ActionResponse)
async def action(req: ActionRequest) -> ActionResponse:
    """
    Execute a benefit action on behalf of an employee.
    Supported actions: add_dependent, upload_document, update_contribution.
    """
    return await handle_action(req.user_id, req.action, req.payload)
