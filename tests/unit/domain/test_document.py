"""Unit tests for the Document domain model."""

import hashlib
import re
from datetime import UTC, datetime, timedelta

import pytest
from pydantic import ValidationError

from docmind.domain import Document
from tests.conftest import DocumentFactory


def test_create_keeps_given_fields(make_document: DocumentFactory) -> None:
    # Arrange + Act
    # Values differ from the fixture defaults, so this fails if create() ignores its arguments.
    doc = make_document(
        title="setup.md",
        content="Run uv sync to install dependencies.",
        source_path="D:/docs/setup.md",
    )

    # Assert
    assert doc.title == "setup.md"
    assert doc.content == "Run uv sync to install dependencies."
    assert doc.source_path == "D:/docs/setup.md"


def test_document_id(make_document: DocumentFactory) -> None:
    doc = make_document()

    assert re.fullmatch(r"[0-9a-f]{12}", doc.id)


def test_content_hash_is_sha256_of_content(make_document: DocumentFactory) -> None:
    doc = make_document(content="hello")

    expected = hashlib.sha256(b"hello").hexdigest()
    assert doc.content_hash == expected


def test_same_content_gives_same_hash(make_document: DocumentFactory) -> None:
    doc1 = make_document(title="Doc 1", content="hello")
    doc2 = make_document(title="Doc 2", content="hello")

    assert doc1.content_hash == doc2.content_hash
    assert doc1.id != doc2.id


def test_different_content_gives_different_hash(make_document: DocumentFactory) -> None:
    doc1 = make_document(title="Doc 1", content="hello")
    doc2 = make_document(title="Doc 2", content="world!")

    assert doc1.content_hash != doc2.content_hash


def test_created_at_is_now_in_utc(make_document: DocumentFactory) -> None:
    before = datetime.now(UTC)
    doc = make_document()
    after = datetime.now(UTC)

    assert doc.created_at.utcoffset() == timedelta(0)
    assert before <= doc.created_at <= after


@pytest.mark.parametrize(
    ("field", "value"),
    [("title", ""), ("title", "x" * 256), ("content", ""), ("source_path", "")],
)
def test_invalid_values_are_rejected(
    make_document: DocumentFactory, field: str, value: str
) -> None:
    with pytest.raises(ValidationError):
        make_document(**{field: value})


def test_json_roundtrip_gives_equal_document(make_document: DocumentFactory) -> None:
    doc = make_document(content='# नमस्ते\nLine with "quotes" and a \\ backslash.')

    loaded = Document.model_validate_json(doc.model_dump_json())

    assert loaded == doc
    assert loaded.created_at.utcoffset() == timedelta(0)
