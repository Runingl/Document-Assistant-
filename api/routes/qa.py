from fastapi import APIRouter, HTTPException, status

from api.models import QARequest, QAResponse
from api import qa_service

router = APIRouter(prefix="/api", tags=["qa"])

@router.post("/qa", response_model=QAResponse)
async def question_answer(request: QARequest):
    """问答接口"""
    if request.document_id not in qa_service.document_service.documents_db:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        result = await qa_service.answer_question(request.document_id, request.question)
        if not result:
            raise HTTPException(status_code=404, detail="Document not found")
        return QAResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in question answering: {str(e)}")