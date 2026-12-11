import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit


CONTENT_DIR = Path(__file__).resolve().parent.parent / "content"
INDEX_FILE_NAME = "flashcards.md"
MARKDOWN_LINK_PATTERN = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


@dataclass(frozen=True)
class CollectionLink:
    id: str
    title: str
    path: Path


def _resolve_collection_path(target: str, content_dir: Path) -> Path:
    parsed_target = urlsplit(target)
    if (
        not parsed_target.path
        or parsed_target.scheme
        or parsed_target.netloc
        or parsed_target.query
        or parsed_target.fragment
        or "\\" in parsed_target.path
    ):
        raise ValueError(f"Invalid collection link target: {target}")

    relative_path = Path(parsed_target.path)
    if relative_path.is_absolute():
        raise ValueError(f"Collection link must be relative: {target}")

    root = content_dir.resolve()
    collection_path = (root / relative_path).resolve()
    try:
        collection_path.relative_to(root)
    except ValueError as exc:
        raise ValueError(f"Collection link is outside the content directory: {target}") from exc

    if collection_path.suffix.lower() != ".md":
        raise ValueError(f"Collection link must target a Markdown file: {target}")

    return collection_path


def parse_collection_index(
    index_text: str,
    content_dir: Path = CONTENT_DIR,
) -> list[CollectionLink]:
    collections = []
    seen_ids = set()

    for match in MARKDOWN_LINK_PATTERN.finditer(index_text):
        title, target = match.groups()
        title = title.strip()
        target = target.strip()
        if not title:
            raise ValueError("Collection link title cannot be empty")

        path = _resolve_collection_path(target, content_dir)
        collection_id = path.stem
        if collection_id in seen_ids:
            raise ValueError(f"Duplicate collection ID: {collection_id}")

        seen_ids.add(collection_id)
        collections.append(CollectionLink(collection_id, title, path))

    return collections


def read_collection_index(content_dir: Path = CONTENT_DIR) -> list[CollectionLink]:
    index_path = content_dir / INDEX_FILE_NAME
    index_text = index_path.read_text(encoding="utf-8")
    return parse_collection_index(index_text, content_dir)


