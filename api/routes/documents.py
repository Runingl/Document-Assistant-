from fastapi import APIRouter, UploadFile, File, HTTPException, status

from api.models import (
    UploadResponse,
    DocumentSummary,
    KeyInfoResponse,
    DocumentListResponse,
    DocumentDetail,
    DeleteResponse,
    HealthResponse
)
from api.services.document_service import document_service

router = APIRouter(prefix="/api", tags=["documents"])

@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...)):
    """上传文档"""
    try:
        content = await file.read()
        result = await document_service.process_upload(file.filename, content)
        return UploadResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")

@router.get("/documents", response_model=DocumentListResponse)
async def list_documents():
    """获取文档列表"""
    result = document_service.list_documents()
    return DocumentListResponse(**result)

@router.get("/documents/{document_id}", response_model=DocumentDetail)
async def get_document(document_id: str):
    """获取文档详情"""
    doc = document_service.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return DocumentDetail(**doc)

@router.delete("/documents/{document_id}", response_model=DeleteResponse)
async def delete_document(document_id: str):
    """删除文档"""
    success = await document_service.delete_document(document_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return DeleteResponse(
        success=True,
        message="Document deleted",
        document_id=document_id
    )

@router.post("/documents/{document_id}/summarize", response_model=DocumentSummary)
async def summarize_document(document_id: str):
    """生成文档摘要"""
    result = await document_service.summarize_document(document_id)
    if not result:
        raise HTTPException(status_code=404, detail="Document not found")
    return DocumentSummary(**result)

@router.post("/documents/{document_id}/extract-info")
async def extract_document_info(document_id: str):
    """提取文档关键信息"""
    result = await document_service.extract_document_info(document_id)
    if not result:
        raise HTTPException(status_code=404, detail="Document not found")
    return KeyInfoResponse(**result)

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查"""
    return HealthResponse(**document_service.get_health_status())