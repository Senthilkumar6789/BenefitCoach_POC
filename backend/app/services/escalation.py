"""
Escalation service.
Generates a conversation summary when a user is escalated to a human agent.
"""
import logging
from app.services.llm_provider import get_llm_provider

logger = logging.getLogger(__name__)

SUMMARY_PROMPT = """You are summarising a benefits support conversation for a human HR agent.
Write a concise 3-5 sentence summary covering:
- What the employee was asking about
- Key details discussed (plan names, actions taken, etc.)
- Why the conversation is being escalated
Keep it professional and factual.
"""


async def generate_escalation_summary(history: list[dict], employee_name: str) -> str:
    """Summarise the conversation for handoff to a human agent."""
    if not history:
        return f"Employee {employee_name} requested to speak with a human agent."

    llm = get_llm_provider()
    # Build a readable transcript
    transcript = "\n".join(
        f"{turn['role'].upper()}: {turn['content']}" for turn in history[-10:]
    )
    messages = [
        {"role": "system", "content": SUMMARY_PROMPT},
        {"role": "user", "content": f"Employee: {employee_name}\n\nTranscript:\n{transcript}"},
    ]
    try:
        summary = await llm.chat(messages, temperature=0.2)
        return summary
    except Exception as e:
        logger.error("Failed to generate escalation summary: %s", e)
        return f"Employee {employee_name} requested human assistance. Please review the chat history."
