from fastapi.testclient import TestClient

import api.index as api
from api.collection_index import CONTENT_DIR, CollectionLink


client = TestClient(api.app)
COLLECTION = CollectionLink(
    "word-roots",
    "Word roots",
    CONTENT_DIR / "word-collection-01.md",
)


def test_health_endpoint() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_cors_allows_browser_get_requests_from_any_origin() -> None:
    response = client.options(
        "/api/collections",
        headers={
            "Origin": "https://flashcards.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "*"
    assert "GET" in response.headers["access-control-allow-methods"]


def test_list_collections_endpoint(monkeypatch) -> None:
    monkeypatch.setattr(api, "read_collection_index", lambda: [COLLECTION])

    response = client.get("/api/collections")

    assert response.status_code == 200
    assert response.json() == {
        "collections": [
            {
                "id": "word-roots",
                "title": "Word roots",
                "url": "/api/collections/word-roots",
            }
        ]
    }


def test_collection_list_openapi_schema_documents_fields() -> None:
    schema = client.get("/openapi.json").json()
    response_schema = schema["paths"]["/api/collections"]["get"]["responses"]["200"][
        "content"
    ]["application/json"]["schema"]
    models = schema["components"]["schemas"]
    collection_schema = models["CollectionSummary"]

    assert response_schema["$ref"].endswith("/CollectionListResponse")
    assert collection_schema["properties"]["id"]["description"]
    assert collection_schema["properties"]["title"]["description"]
    assert collection_schema["properties"]["url"]["description"]


def test_get_collection_endpoint(monkeypatch) -> None:
    monkeypatch.setattr(api, "read_collection_index", lambda: [COLLECTION])
    monkeypatch.setattr(api, "read_collection_file", lambda collection: "# Word roots\n")

    response = client.get("/api/collections/word-roots")

    assert response.status_code == 200
    assert response.json() == {
        "id": "word-roots",
        "title": "Word roots",
        "markdown": "# Word roots\n",
    }


def test_get_collection_rejects_unlisted_id(monkeypatch) -> None:
    monkeypatch.setattr(api, "read_collection_index", lambda: [COLLECTION])

    response = client.get("/api/collections/unknown")

    assert response.status_code == 404
    assert response.json() == {"detail": "Collection not found"}


def test_get_collection_returns_404_for_missing_file(monkeypatch) -> None:
    monkeypatch.setattr(api, "read_collection_index", lambda: [COLLECTION])

    def missing_file(collection: CollectionLink) -> str:
        raise FileNotFoundError("private path")

    monkeypatch.setattr(api, "read_collection_file", missing_file)

    response = client.get("/api/collections/word-roots")

    assert response.status_code == 404
    assert response.json() == {"detail": "Collection not found"}


def test_get_collection_returns_500_for_unreadable_file(monkeypatch) -> None:
    monkeypatch.setattr(api, "read_collection_index", lambda: [COLLECTION])

    def unreadable_file(collection: CollectionLink) -> str:
        raise PermissionError("private path")

    monkeypatch.setattr(api, "read_collection_file", unreadable_file)

    response = client.get("/api/collections/word-roots")

    assert response.status_code == 500
    assert response.json() == {"detail": "Unable to read the collection"}


def test_collection_index_read_error_does_not_expose_details(monkeypatch) -> None:
    def unreadable_index() -> list[CollectionLink]:
        raise PermissionError("private path")

    monkeypatch.setattr(api, "read_collection_index", unreadable_index)

    response = client.get("/api/collections")

    assert response.status_code == 500
    assert response.json() == {"detail": "Unable to read the collection index"}
