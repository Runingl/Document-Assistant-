import pytest
import os
import tempfile
from api.services.document_service import DocumentService, UPLOAD_DIR, MAX_FILE_SIZE


@pytest.fixture
def document_service():
    return DocumentService()


def test_document_service_initialization(document_service):
    assert document_service.document_count == 0
    assert len(document_service.documents_db) == 0


def test_validate_file_extension(document_service):
    assert document_service.validate_file_extension("test.pdf") == True
    assert document_service.validate_file_extension("test.txt") == True
    assert document_service.validate_file_extension("test.md") == True
    assert document_service.validate_file_extension("test.json") == True
    assert document_service.validate_file_extension("test.exe") == False
    assert document_service.validate_file_extension("test.docx") == False


def test_validate_file_size(document_service):
    small_content = b"x" * 100
    assert document_service.validate_file_size(small_content) == True

    large_content = b"x" * (MAX_FILE_SIZE + 1)
    assert document_service.validate_file_size(large_content) == False


def test_validate_file_path(document_service):
    safe_path = os.path.join(UPLOAD_DIR, "test.pdf")
    assert document_service.validate_file_path(safe_path) == True

    unsafe_path = "/etc/passwd"
    assert document_service.validate_file_path(unsafe_path) == False


def test_check_document_limit(document_service):
    assert document_service.check_document_limit() == False

    document_service.document_count = 100
    assert document_service.check_document_limit() == True


def test_get_allowed_extensions(document_service):
    extensions = document_service.get_allowed_extensions()
    assert ".pdf" in extensions
    assert ".txt" in extensions
    assert ".md" in extensions
    assert ".json" in extensions


def test_get_max_file_size_mb(document_service):
    max_size_mb = document_service.get_max_file_size_mb()
    assert max_size_mb == 10


def test_get_max_documents(document_service):
    max_docs = document_service.get_max_documents()
    assert max_docs == 100


def test_get_health_status(document_service):
    health = document_service.get_health_status()
    assert health["status"] == "healthy"
    assert health["documents_count"] == 0
    assert health["max_documents"] == 100
    assert health["version"] == "1.0.0"


def test_list_documents(document_service):
    result = document_service.list_documents()
    assert "documents" in result
    assert "total" in result
    assert result["total"] == 0


def test_get_document_not_found(document_service):
    result = document_service.get_document("nonexistent-id")
    assert result is None
