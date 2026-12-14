from datetime import UTC, datetime
from pathlib import Path

import pytest

from docmind.storage import JsonDocumentRepository
from docmind.storage.base import DocumentRepository
from tests.conftest import DocumentFactory


@pytest.fixture
def repo(tmp_path: Path) -> JsonDocumentRepository:
    return JsonDocumentRepository(tmp_path / "documents.json")


def test_new_repository_is_empty(repo: JsonDocumentRepository) -> None:
    documents = repo.list_all()
    assert len(documents) == 0


def test_add_then_get_returns_equal_document(
    repo: JsonDocumentRepository, make_document: DocumentFactory
) -> None:
    doc = make_document()
    repo.add(doc)

    loaded = repo.get(doc.id)

    assert loaded == doc


def test_get_unknown_id_returns_none(repo: JsonDocumentRepository) -> None:
    assert repo.get("12345") is None


def test_get_by_hash_finds_document(
    repo: JsonDocumentRepository, make_document: DocumentFactory
) -> None:
    first_doc = make_document(content="first")
    second_doc = make_document(content="second")

    repo.add(first_doc)
    repo.add(second_doc)

    assert repo.get_by_hash(second_doc.content_hash) == second_doc


def test_get_by_hash_unknown_returns_none(
    repo: JsonDocumentRepository, make_document: DocumentFactory
) -> None:
    doc = make_document(content="first")
    repo.add(doc)

    assert repo.get_by_hash("0" * 64) is None


def test_list_all_returns_oldest_first(
    repo: JsonDocumentRepository, make_document: DocumentFactory
) -> None:
    older = make_document(content="first").model_copy(
        update={"created_at": datetime(2026, 1, 1, tzinfo=UTC)}
    )

    newer = make_document(content="second").model_copy(
        update={"created_at": datetime(2026, 1, 2, tzinfo=UTC)}
    )

    repo.add(newer)
    repo.add(older)

    ids = [doc.id for doc in repo.list_all()]
    assert ids == [older.id, newer.id]


def test_delete_existing_returns_true_and_removes(
    repo: JsonDocumentRepository, make_document: DocumentFactory
) -> None:
    doc = make_document()

    repo.add(doc)
    assert repo.delete(doc.id) is True
    assert repo.get(doc.id) is None


def test_delete_unknown_id_returns_false(repo: JsonDocumentRepository) -> None:
    assert repo.delete("1") is False


def test_delete_keeps_other_documents(
    repo: JsonDocumentRepository, make_document: DocumentFactory
) -> None:
    first_doc = make_document()
    second_doc = make_document()

    repo.add(first_doc)
    repo.add(second_doc)

    repo.delete(second_doc.id)

    ids = [doc.id for doc in repo.list_all()]
    assert ids == [first_doc.id]


def test_non_english_content_survives_saving(
    tmp_path: Path, make_document: DocumentFactory
) -> None:
    path = tmp_path / "documents.json"
    doc = make_document(content="# नमस्ते दुनिया\nHindi text must survive saving.")
    JsonDocumentRepository(path).add(doc)

    # A new instance reads only from disk, so this checks what was really saved.
    loaded = JsonDocumentRepository(path).get(doc.id)

    assert loaded == doc
    assert "नमस्ते" in path.read_text(encoding="utf-8")


# mypy checks that JsonDocumentRepository fulfills the DocumentRepository contract.
_: DocumentRepository = JsonDocumentRepository(Path("unused.json"))
