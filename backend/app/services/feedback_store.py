"""
In-memory feedback store.
Persists thumbs-up/down ratings for chat responses.
Replace with a DB write in production.
"""
from datetime import datetime, timezone
from app.models.feedback import FeedbackRequest, FeedbackRecord

_feedback: list[FeedbackRecord] = []


def save_feedback(req: FeedbackRequest) -> FeedbackRecord:
    record = FeedbackRecord(
        **req.model_dump(),
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
    _feedback.append(record)
    return record


def get_all_feedback() -> list[FeedbackRecord]:
    return list(_feedback)
