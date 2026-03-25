"""
Intent classification service.
Uses structured JSON output from the LLM to classify user queries.
"""
import json
import logging
from app.models.chat import Intent
from app.services.llm_provider import get_llm_provider

logger = logging.getLogger(__name__)

INTENT_SYSTEM_PROMPT = """You are an intent classifier for a Benefits Coach chatbot.

Classify the user message into exactly ONE of these intents:
- benefits_qa        : General question about benefits plans, coverage, costs
- personal_benefits  : Question about the employee's own specific benefits/enrollment
- life_event         : Marriage, new baby, divorce, or other qualifying life event
- document_upload    : User wants to upload or submit a document
- action             : User wants to perform an action (add dependent, change contribution, etc.)
- escalation         : User wants to speak to a human / HR representative
- out_of_scope       : Medical advice, legal advice, financial advice, or unrelated topic

Respond ONLY with valid JSON in this exact format:
{"intent": "<intent_value>", "confidence": <0.0-1.0>, "reason": "<one sentence>"}
"""


async def classify_intent(message: str) -> Intent:
    """Returns the classified Intent enum value."""
    llm = get_llm_provider()
    messages = [
        {"role": "system", "content": INTENT_SYSTEM_PROMPT},
        {"role": "user", "content": message},
    ]
    try:
        raw = await llm.chat(messages, temperature=0.0)
        # Strip markdown code fences if present
        raw = raw.strip().strip("```json").strip("```").strip()
        data = json.loads(raw)
        intent_str = data.get("intent", "benefits_qa")
        logger.debug("Intent classified: %s (%.2f) — %s",
                     intent_str, data.get("confidence", 0), data.get("reason", ""))
        return Intent(intent_str)
    except Exception as e:
        logger.warning("Intent classification failed (%s), defaulting to benefits_qa", e)
        return Intent.benefits_qa
