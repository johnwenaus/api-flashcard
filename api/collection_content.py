from pathlib import Path

from .collection_index import CONTENT_DIR, CollectionLink


def read_collection_file(
    collection: CollectionLink,
    content_dir: Path = CONTENT_DIR,
) -> str:
    root = content_dir.resolve()
    collection_path = collection.path.resolve()
    try:
        collection_path.relative_to(root)
    except ValueError as exc:
        raise ValueError("Collection file is outside the content directory") from exc

    if collection_path.suffix.lower() != ".md":
        raise ValueError("Collection file must be Markdown")

    return collection_path.read_text(encoding="utf-8")
