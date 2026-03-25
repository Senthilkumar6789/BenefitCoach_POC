"""
Action handler service.
Executes mock benefit actions and returns structured results.
"""
import logging
from app.models.action import ActionType, ActionResponse
from app.utils.data_loader import get_data_store

logger = logging.getLogger(__name__)


async def handle_action(user_id: str, action: ActionType, payload: dict) -> ActionResponse:
    store = get_data_store()

    if action == ActionType.add_dependent:
        required = {"name", "relationship", "age"}
        missing = required - payload.keys()
        if missing:
            return ActionResponse(
                action_taken="add_dependent",
                status="error",
                details={"error": f"Missing fields: {', '.join(missing)}"},
            )
        success = store.add_dependent(user_id, {
            "name": payload["name"],
            "relationship": payload["relationship"],
            "age": int(payload["age"]),
        })
        return ActionResponse(
            action_taken="add_dependent",
            status="success" if success else "error",
            details={"dependent_name": payload["name"]} if success
                    else {"error": "Employee not found"},
        )

    elif action == ActionType.upload_document:
        doc_name = payload.get("document_name", "")
        if not doc_name:
            return ActionResponse(
                action_taken="upload_document",
                status="error",
                details={"error": "document_name is required"},
            )
        success = store.track_document(user_id, doc_name)
        return ActionResponse(
            action_taken="upload_document",
            status="success" if success else "error",
            details={"document": doc_name, "tracked": success},
        )

    elif action == ActionType.update_contribution:
        account_type = payload.get("account_type", "")
        amount = payload.get("amount")
        if not account_type or amount is None:
            return ActionResponse(
                action_taken="update_contribution",
                status="error",
                details={"error": "account_type and amount are required"},
            )
        success = store.update_contribution(user_id, account_type, float(amount))
        return ActionResponse(
            action_taken="update_contribution",
            status="success" if success else "error",
            details={"account_type": account_type, "new_amount": amount} if success
                    else {"error": "Account not found"},
        )

    return ActionResponse(
        action_taken=str(action),
        status="error",
        details={"error": "Unknown action"},
    )
