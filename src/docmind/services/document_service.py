from pathlib import Path

from docmind.config import Settings
from docmind.domain import Document
from docmind.domain.errors import (
    DocumentNotFoundError,
    DuplicateDocumentError,
    InvalidDocumentError,
)
from docmind.storage import DocumentRepository


class DocumentService:
    def __init__(self, repo: DocumentRepository, settings: Settings):
        self._repo = repo
        self._settings = settings

    def add_from_path(self, path: Path) -> Document:
        self._validate_file(path)
        content = self._read_text(path)

        document = Document.create(
            title=path.name, content=content, source_path=str(path.resolve())
        )
        existing = self._repo.get_by_hash(document.content_hash)
        if existing is not None:
            raise DuplicateDocumentError(existing.id)

        self._repo.add(document)
        return document

    def get(self, doc_id: str) -> Document:
        document = self._repo.get(doc_id)
        if document is None:
            raise DocumentNotFoundError(doc_id)

        return document

    def list_documents(self) -> list[Document]:
        return self._repo.list_all()

    def delete(self, doc_id: str) -> None:
        if not self._repo.delete(doc_id):
            raise DocumentNotFoundError(doc_id)

    # helper methods
    def _validate_file(self, path: Path) -> None:
        if not path.is_file():
            raise InvalidDocumentError(f"file not found: {path}")

        allowed = self._settings.allowed_extensions
        if path.suffix.lower() not in allowed:
            allowed_list = ", ".join(sorted(allowed))
            raise InvalidDocumentError(
                f"unsupported file type '{path.suffix}', allowed: {allowed_list}"
            )

        # Check the size before reading, so huge files are never loaded into memory.
        if path.stat().st_size > self._settings.max_file_size_bytes:
            raise InvalidDocumentError(
                f"file is larger than {self._settings.max_file_size} MB"
            )

    def _read_text(self, path: Path) -> str:
        try:
            content = path.read_text(encoding="utf-8").strip()
        except UnicodeDecodeError:
            raise InvalidDocumentError("file is not valid UTF-8 text") from None

        if not content:
            raise InvalidDocumentError("file is empty")
        return content
