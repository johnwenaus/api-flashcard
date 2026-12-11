from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """API availability status."""

    status: str = Field(description="Current API status.")


class CollectionSummary(BaseModel):
    """A collection's identifying information and content endpoint."""

    id: str = Field(description="Stable collection ID derived from its Markdown filename.")
    title: str = Field(description="Collection title from the Markdown index.")
    url: str = Field(description="Relative API URL for retrieving this collection.")


class CollectionListResponse(BaseModel):
    """Collections available through the API."""

    collections: list[CollectionSummary] = Field(
        description="Collections listed in the Markdown index."
    )


class CollectionContentResponse(BaseModel):
    """A collection and its Markdown content."""

    id: str = Field(description="Stable collection ID.")
    title: str = Field(description="Collection title from the Markdown index.")
    markdown: str = Field(description="Raw Markdown content of the collection.")
