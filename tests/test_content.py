from pathlib import Path

import pytest

from api.collection_content import read_collection_file
from api.collection_index import (
    CollectionLink,
    parse_collection_index,
    read_collection_index,
)


def test_read_collection_index_and_file(tmp_path: Path) -> None:
    content_dir = tmp_path / "content"
    content_dir.mkdir()
    (content_dir / "flashcards.md").write_text(
        "[Word roots](./word-roots.md)\n",
        encoding="utf-8",
    )
    (content_dir / "word-roots.md").write_text("# Word roots\n", encoding="utf-8")

    [collection] = read_collection_index(content_dir)

    assert collection.id == "word-roots"
    assert collection.title == "Word roots"
    assert read_collection_file(collection, content_dir) == "# Word roots\n"


@pytest.mark.parametrize(
    "target",
    ["../outside.md", "/outside.md", "https://example.com/collection.md"],
)
def test_parse_collection_index_rejects_unsafe_targets(
    tmp_path: Path,
    target: str,
) -> None:
    with pytest.raises(ValueError):
        parse_collection_index(f"[Collection]({target})", tmp_path)


def test_read_collection_file_rejects_path_outside_content_dir(tmp_path: Path) -> None:
    outside_file = tmp_path / "outside.md"
    outside_file.write_text("not a collection", encoding="utf-8")
    collection = CollectionLink("outside", "Outside", outside_file)

    with pytest.raises(ValueError, match="outside the content directory"):
        read_collection_file(collection, tmp_path / "content")
