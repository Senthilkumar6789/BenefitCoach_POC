"""POST /documents/upload — upload and extract text from a benefit document."""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.services.document_service import extract_text_from_file
from app.utils.data_loader import get_data_store

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload")
async def upload_document(
    employee_id: str = Form(...),
    document_name: str = Form(...),
    file: UploadFile = File(...),
) -> dict:
    """
    Upload a document (PDF or other) for an employee.
    Extracts text content and tracks the document in the employee's record.
    """
    store = get_data_store()
    if not store.employees.get(employee_id):
        raise HTTPException(status_code=404, detail="Employee not found")

    file_bytes = await file.read()
    text = extract_text_from_file(file_bytes, file.filename or document_name)
    store.track_document(employee_id, document_name)

    return {
        "status": "success",
        "document_name": document_name,
        "employee_id": employee_id,
        "extracted_chars": len(text),
        "preview": text[:300] if text else "(no text extracted)",
    }


@router.get("/{employee_id}")
def get_documents(employee_id: str) -> dict:
    """Return document tracking status for an employee."""
    store = get_data_store()
    doc = store.documents.get(employee_id)
    if not doc:
        raise HTTPException(status_code=404, detail="No document records found")
    return doc.model_dump()
