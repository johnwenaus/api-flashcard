from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .collection_content import read_collection_file
from .collection_index import read_collection_index
from .schemas import (
    CollectionContentResponse,
    CollectionListResponse,
    CollectionSummary,
    HealthResponse,
)


app = FastAPI(
    title="Flashcard API",
    description="Read-only API for flashcard collections.",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


def _load_collections():
    try:
        return read_collection_index()
    except (OSError, ValueError) as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to read the collection index",
        ) from exc


@app.get("/api/health")
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get("/api/collections")
def list_collections() -> CollectionListResponse:
    collections = _load_collections()
    return CollectionListResponse(
        collections=[
            CollectionSummary(
                id=collection.id,
                title=collection.title,
                url=f"/api/collections/{collection.id}",
            )
            for collection in collections
        ]
    )


@app.get("/api/collections/{collection_id}")
def get_collection(collection_id: str) -> CollectionContentResponse:
    collection = next(
        (item for item in _load_collections() if item.id == collection_id),
        None,
    )
    if collection is None:
        raise HTTPException(status_code=404, detail="Collection not found")

    try:
        markdown = read_collection_file(collection)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Collection not found") from exc
    except (OSError, ValueError) as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to read the collection",
        ) from exc

    return CollectionContentResponse(
        id=collection.id,
        title=collection.title,
        markdown=markdown,
    )
