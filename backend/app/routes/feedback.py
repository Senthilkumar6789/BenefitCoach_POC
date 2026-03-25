"""POST /feedback — store thumbs-up/down on a response."""
from fastapi import APIRouter
from app.models.feedback import FeedbackRequest, FeedbackRecord
from app.services.feedback_store import save_feedback, get_all_feedback

router = APIRouter(prefix="/feedback", tags=["Feedback"])


@router.post("", response_model=FeedbackRecord)
def submit_feedback(req: FeedbackRequest) -> FeedbackRecord:
    """Store user feedback (thumbs up/down) for a chat response."""
    return save_feedback(req)


@router.get("", response_model=list[FeedbackRecord])
def list_feedback() -> list[FeedbackRecord]:
    """Retrieve all stored feedback (admin use)."""
    return get_all_feedback()
