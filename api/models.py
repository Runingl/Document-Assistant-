from pydantic import BaseModel, Field
from typing import Optional, List

class QARequest(BaseModel):
    document_id: str = Field(..., min_length=1, description="文档ID")
    question: str = Field(..., min_length=1, max_length=1000, description="问题内容")

class QAResponse(BaseModel):
    answer: str = Field(..., description="回答内容")
    success: bool = Field(True, description="是否成功")

class UploadResponse(BaseModel):
    success: bool = Field(..., description="是否成功")
    document_id: str = Field(..., description="文档ID")
    filename: str = Field(..., description="文件名")
    status: str = Field(..., description="状态")
    message: Optional[str] = Field(None, description="消息")

class DocumentSummary(BaseModel):
    success: bool = Field(..., description="是否成功")
    document_id: str = Field(..., description="文档ID")
    summary: str = Field(..., description="摘要内容")
    message: Optional[str] = Field(None, description="消息")

class KeyInfoResponse(BaseModel):
    success: bool = Field(..., description="是否成功")
    document_id: str = Field(..., description="文档ID")
    key_info: dict = Field(..., description="关键信息")
    message: Optional[str] = Field(None, description="消息")

class HealthResponse(BaseModel):
    status: str = Field(..., description="健康状态")
    documents_count: int = Field(..., description="文档数量")
    max_documents: int = Field(..., description="最大文档数")
    version: str = Field(..., description="API版本")

class DocumentInfo(BaseModel):
    id: str
    filename: str
    status: str
    summary: Optional[str] = None
    has_key_info: bool = False

class DocumentListResponse(BaseModel):
    documents: List[DocumentInfo]
    total: int

class DocumentDetail(BaseModel):
    id: str
    filename: str
    filepath: str
    status: str
    summary: Optional[str] = None
    key_info: Optional[dict] = None

class DeleteResponse(BaseModel):
    success: bool
    message: str
    document_id: str