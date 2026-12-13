"""Exceptions raised by DocMind. The MCP layer turns them into messages."""


class DocMindError(Exception):
    """Base class for all expected DocMind errors."""


class DocumentNotFoundError(DocMindError):
    """No document exists with the given id."""

    def __init__(self, doc_id: str) -> None:
        super().__init__(f"No document with id '{doc_id}'.")
        self.doc_id = doc_id


class InvalidDocumentError(DocMindError):
    """The input can't become a document: missing, wrong type, too large, empty."""

    def __init__(self, reason: str) -> None:
        super().__init__(f"Invalid document: {reason}.")
        self.reason = reason


class DuplicateDocumentError(DocMindError):
    """A document with the same content already exists."""

    def __init__(self, existing_id: str) -> None:
        super().__init__(f"This document already exists with id '{existing_id}'.")
        self.existing_id = existing_id
