"""
Core chat service.
Orchestrates: intent classification → guardrails → KB retrieval
→ personalisation → response generation → action execution → escalation.
"""
import logging
import json
from app.models.chat import ChatRequest, ChatResponse, Intent, ActionInfo
from app.models.employee import UserContext
from app.services.intent_classifier import classify_intent
from app.services.knowledge_base import get_kb_service
from app.services.guardrails import check_guardrails
from app.services.escalation import generate_escalation_summary
from app.services.action_handler import handle_action
from app.services.llm_provider import get_llm_provider
from app.utils.data_loader import get_data_store
from app.utils.session_store import session_store
from app.utils.prompt_builder import build_chat_prompt

logger = logging.getLogger(__name__)


async def process_chat(req: ChatRequest) -> ChatResponse:
    store = get_data_store()
    sessions = session_store()

    # --- 1. Resolve or create session ---
    session_id = req.session_id or sessions.create_session(req.user_id)

    # --- 2. Load user context ---
    user_ctx = store.get_user_context(req.user_id)
    if not user_ctx:
        return ChatResponse(
            session_id=session_id,
            user_id=req.user_id,
            intent=Intent.benefits_qa,
            response="I couldn't find your employee profile. Please contact HR for assistance.",
        )

    # --- 3. Guardrails check (fast, no LLM call) ---
    blocked = check_guardrails(req.message)
    if blocked:
        sessions.append_turn(session_id, "user", req.message)
        sessions.append_turn(session_id, "assistant", blocked)
        return ChatResponse(
            session_id=session_id,
            user_id=req.user_id,
            intent=Intent.out_of_scope,
            response=blocked,
        )

    # --- 4. Classify intent ---
    intent = await classify_intent(req.message)
    logger.info("user=%s intent=%s", req.user_id, intent)

    # --- 5. Retrieve relevant KB snippets ---
    kb = get_kb_service()
    plan_snippets = await kb.retrieve(req.message, top_k=2)

    # --- 6. Build prompt and generate response ---
    history = sessions.get_history(session_id)
    messages = build_chat_prompt(req.message, user_ctx, plan_snippets, history)
    llm = get_llm_provider()
    response_text = await llm.chat(messages)

    # --- 7. Handle action intent ---
    action_result = None
    if intent == Intent.action:
        action_result = await _extract_and_execute_action(req.user_id, req.message, response_text)
        if action_result:
            # Update response to confirm action
            response_text = f"{response_text}\n\n✅ Action completed: {action_result.action_taken}"

    # --- 8. Handle escalation ---
    escalated = False
    escalation_summary = None
    if intent == Intent.escalation:
        escalated = True
        escalation_summary = await generate_escalation_summary(
            history, user_ctx.employee.name
        )
        response_text = (
            "I've flagged your conversation for an HR representative who will follow up shortly. "
            f"Here's a quick summary of what we discussed:\n\n{escalation_summary}"
        )

    # --- 9. Persist turn to session history ---
    sessions.append_turn(session_id, "user", req.message)
    sessions.append_turn(session_id, "assistant", response_text)

    return ChatResponse(
        session_id=session_id,
        user_id=req.user_id,
        intent=intent,
        response=response_text,
        actions=action_result,
        escalated=escalated,
        escalation_summary=escalation_summary,
    )


async def _extract_and_execute_action(user_id: str, message: str, llm_response: str) -> ActionInfo | None:
    """
    Use LLM to extract action parameters from the conversation and execute.
    """
    llm = get_llm_provider()
    
    extraction_prompt = f"""Extract action details from this user request.

User message: {message}
Assistant response: {llm_response}

Determine:
1. What action type: add_dependent, upload_document, or update_contribution
2. Extract the required parameters

Respond with JSON only:
{{
  "action": "add_dependent|upload_document|update_contribution",
  "payload": {{
    // action-specific fields
  }}
}}

If no clear action can be extracted, respond with: {{"action": null}}
"""
    
    try:
        extraction = await llm.chat([{"role": "user", "content": extraction_prompt}], temperature=0.0)
        extraction = extraction.strip().strip("```json").strip("```").strip()
        data = json.loads(extraction)
        
        if not data.get("action"):
            return None
        
        from app.models.action import ActionType
        action_type = ActionType(data["action"])
        result = await handle_action(user_id, action_type, data.get("payload", {}))
        
        return ActionInfo(
            action_taken=result.action_taken,
            status=result.status,
            details=result.details,
        )
    except Exception as e:
        logger.warning("Failed to extract/execute action: %s", e)
        return None
