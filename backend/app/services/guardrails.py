"""
Guardrails service.
Detects restricted query types and returns a safe fallback response
before the query ever reaches the main LLM.
"""
import re

# Patterns that indicate out-of-scope requests
_RESTRICTED_PATTERNS = [
    # Medical advice
    r"\b(diagnos|prescri|medic(ation|ine)|symptom|treat(ment)?|dosage|drug interaction)\b",
    # Legal advice
    r"\b(sue|lawsuit|legal action|attorney|lawyer|court|litigation|contract law)\b",
    # Financial / investment advice
    r"\b(invest(ment|ing)?|stock|portfolio|tax advice|retirement planning|401k advice)\b",
]

_COMPILED = [re.compile(p, re.IGNORECASE) for p in _RESTRICTED_PATTERNS]

FALLBACK_RESPONSES = {
    "medical": (
        "I'm not able to give medical advice. For health-related questions, "
        "please consult your doctor or call the 24/7 nurse line on the back of your insurance card."
    ),
    "legal": (
        "I can't provide legal advice. Please reach out to a licensed attorney "
        "or contact HR for guidance on workplace-related legal matters."
    ),
    "financial": (
        "I'm not able to give personalised financial or investment advice. "
        "For retirement or investment questions, consider speaking with a certified financial planner."
    ),
}


def check_guardrails(message: str) -> str | None:
    """
    Returns a safe fallback string if the message is restricted, else None.
    """
    lower = message.lower()

    # Check medical
    if _COMPILED[0].search(lower):
        return FALLBACK_RESPONSES["medical"]

    # Check legal
    if _COMPILED[1].search(lower):
        return FALLBACK_RESPONSES["legal"]

    # Check financial
    if _COMPILED[2].search(lower):
        return FALLBACK_RESPONSES["financial"]

    return None
