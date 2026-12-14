"""Storage interface: what any document store must be able to do."""

from typing import Protocol

from docmind.domain import Document


class DocumentRepository(Protocol):
    """Stores and loads documents.

    Implementations only persist data. They don't validate, detect duplicates or
    raise business errors; the service layer makes those decisions.
    """

    def add(self, document: Document) -> None:
        """Save a new document."""
        ...

    def get(self, doc_id: str) -> Document | None:
        """Return the document with this id, or None if there is none."""
        ...

    def get_by_hash(self, content_hash: str) -> Document | None:
        """Return the document with this content hash, or None if there is none."""
        ...

    def list_all(self) -> list[Document]:
        """Return all documents, oldest first."""
        ...

    def delete(self, doc_id: str) -> bool:
        """Delete the document with this id. Return True if one was deleted."""
        ...
