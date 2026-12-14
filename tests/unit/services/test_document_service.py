import hashlib
from collections.abc import Callable
from pathlib import Path

import pytest

from docmind.config import Settings
from docmind.domain.errors import (
    DocumentNotFoundError,
    DuplicateDocumentError,
    InvalidDocumentError,
)
from docmind.services.document_service import DocumentService
from docmind.storage import JsonDocumentRepository

WriteFile = Callable[[str, str | bytes], Path]


@pytest.fixture
def repo(tmp_path: Path) -> JsonDocumentRepository:
    return JsonDocumentRepository(tmp_path / "documents.json")


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(data_dir=tmp_path, max_file_size=1)


@pytest.fixture
def service(repo: JsonDocumentRepository, settings: Settings) -> DocumentService:
    return DocumentService(repo, settings)


@pytest.fixture
def write_file(tmp_path: Path) -> WriteFile:
    def _write(name: str, data: str | bytes) -> Path:
        path = tmp_path / name
        if isinstance(data, bytes):
            path.write_bytes(data)
        else:
            path.write_text(data, encoding="utf-8")
        return path

    return _write


def test_add_valid_file_returns_document(
    service: DocumentService, write_file: WriteFile
) -> None:
    path = write_file("notes.md", "hello")

    doc = service.add_from_path(path)

    assert doc.title == "notes.md"
    assert doc.content == "hello"


def test_missing_file_is_rejected(service: DocumentService, tmp_path: Path) -> None:
    path = tmp_path / "missing.md"  # never created

    with pytest.raises(InvalidDocumentError, match="not found"):
        service.add_from_path(path)


def test_unsupported_extension_is_rejected(
    service: DocumentService, write_file: WriteFile
) -> None:
    path = write_file("report.pdf", "some text")

    with pytest.raises(InvalidDocumentError, match="unsupported"):
        service.add_from_path(path)


def test_file_over_size_limit_is_rejected(
    service: DocumentService, write_file: WriteFile
) -> None:
    path = write_file("sample.md", "x" * (1024 * 1024 + 1))

    with pytest.raises(InvalidDocumentError, match="larger"):
        service.add_from_path(path)


def test_non_utf8_file_is_rejected(
    service: DocumentService, write_file: WriteFile
) -> None:
    path = write_file("sample.md", b"\xff\xfe\x00")

    with pytest.raises(InvalidDocumentError, match="UTF-8"):
        service.add_from_path(path)


@pytest.mark.parametrize("content", ["", "  ", "\n\n"])
def test_empty_or_blank_file_is_rejected(
    service: DocumentService, write_file: WriteFile, content: str
) -> None:
    path = write_file("sample.md", content)

    with pytest.raises(InvalidDocumentError, match="empty"):
        service.add_from_path(path)


def test_windows_line_endings_are_normalized(
    service: DocumentService, write_file: WriteFile
) -> None:
    # Bytes, not text: on Windows write_text would turn "\n" into "\r\n" by itself.
    path = write_file("windows.md", b"line1\r\nline2")

    doc = service.add_from_path(path)

    assert doc.content == "line1\nline2"
    assert doc.content_hash == hashlib.sha256(b"line1\nline2").hexdigest()


def test_same_content_twice_raises_duplicate(
    service: DocumentService, write_file: WriteFile
) -> None:
    path_1 = write_file("sample1.md", "hello mcp server")
    path_2 = write_file("sample2.md", "hello mcp server")

    doc_1 = service.add_from_path(path_1)

    with pytest.raises(DuplicateDocumentError, match=doc_1.id):
        service.add_from_path(path_2)


def test_get_unknown_id_raises_not_found(service: DocumentService) -> None:
    with pytest.raises(DocumentNotFoundError, match="missing"):
        service.get("missing")


def test_delete_unknown_id_raises_not_found(service: DocumentService) -> None:
    with pytest.raises(DocumentNotFoundError, match="missing"):
        service.delete("missing")


def test_delete_then_get_raises_not_found(
    service: DocumentService, write_file: WriteFile
) -> None:
    path = write_file("sample.md", "hello")

    doc = service.add_from_path(path)
    service.delete(doc.id)

    with pytest.raises(DocumentNotFoundError, match=doc.id):
        service.get(doc.id)
