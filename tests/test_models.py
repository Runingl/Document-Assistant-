import pytest
from pydantic import ValidationError
from api.models import (
    QARequest,
    QAResponse,
    UploadResponse,
    DocumentSummary,
    KeyInfoResponse,
    HealthResponse,
    DocumentListResponse,
    DocumentDetail,
    DeleteResponse
)


def test_qa_request_valid():
    request = QARequest(document_id="test-id", question="测试问题")
    assert request.document_id == "test-id"
    assert request.question == "测试问题"


def test_qa_request_missing_question():
    with pytest.raises(ValidationError):
        QARequest(document_id="test-id")


def test_qa_response_valid():
    response = QAResponse(success=True, answer="测试答案")
    assert response.success == True
    assert response.answer == "测试答案"


def test_upload_response_valid():
    response = UploadResponse(
        success=True,
        document_id="test-id",
        filename="test.pdf",
        status="ready",
        message="上传成功"
    )
    assert response.success == True
    assert response.document_id == "test-id"


def test_document_summary_valid():
    summary = DocumentSummary(
        success=True,
        document_id="test-id",
        summary="这是摘要内容",
        message="摘要生成成功"
    )
    assert summary.success == True
    assert summary.summary == "这是摘要内容"


def test_key_info_response_valid():
    key_info = {
        "title": "测试标题",
        "summary": "测试摘要",
        "key_points": ["要点1", "要点2"],
        "contacts": ["contact@example.com"]
    }
    response = KeyInfoResponse(
        success=True,
        document_id="test-id",
        key_info=key_info,
        message="信息提取成功"
    )
    assert response.success == True
    assert response.key_info["title"] == "测试标题"


def test_health_response_valid():
    response = HealthResponse(
        status="healthy",
        documents_count=5,
        max_documents=100,
        version="1.0.0"
    )
    assert response.status == "healthy"
    assert response.documents_count == 5


def test_document_list_response_valid():
    response = DocumentListResponse(
        documents=[],
        total=0
    )
    assert response.total == 0
    assert len(response.documents) == 0


def test_document_detail_valid():
    detail = DocumentDetail(
        id="test-id",
        filename="test.pdf",
        filepath="/path/to/file",
        status="ready"
    )
    assert detail.id == "test-id"
    assert detail.status == "ready"


def test_delete_response_valid():
    response = DeleteResponse(
        success=True,
        message="删除成功",
        document_id="test-id"
    )
    assert response.success == True
    assert response.document_id == "test-id"
