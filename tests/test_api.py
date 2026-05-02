import pytest
from httpx import AsyncClient
from api.main import app


@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_root_endpoint(client):
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Document Assistant API is running"
    assert "docs_url" in data
    assert "health_url" in data


@pytest.mark.asyncio
async def test_health_endpoint(client):
    response = await client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "documents_count" in data
    assert "max_documents" in data
    assert "version" in data


@pytest.mark.asyncio
async def test_list_documents_empty(client):
    response = await client.get("/api/documents")
    assert response.status_code == 200
    data = response.json()
    assert "documents" in data
    assert "total" in data
    assert data["total"] == 0


@pytest.mark.asyncio
async def test_get_document_not_found(client):
    response = await client.get("/api/documents/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_document_not_found(client):
    response = await client.delete("/api/documents/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_summarize_document_not_found(client):
    response = await client.post("/api/documents/nonexistent-id/summarize")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_extract_info_not_found(client):
    response = await client.post("/api/documents/nonexistent-id/extract-info")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_qa_without_document(client):
    response = await client.post("/api/qa", json={
        "document_id": "nonexistent-id",
        "question": "测试问题"
    })
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_qa_invalid_request(client):
    response = await client.post("/api/qa", json={
        "question": "测试问题"
    })
    assert response.status_code == 422
