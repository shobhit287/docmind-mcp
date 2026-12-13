"""Shared test fixtures. pytest loads this file automatically for every test."""

from collections.abc import Callable

import pytest

from docmind.domain import Document

DocumentFactory = Callable[..., Document]


@pytest.fixture
def make_document() -> DocumentFactory:
    """Build a valid Document; override any field by keyword, e.g. make_document(content="x")."""

    def _make(
        *,
        title: str = "kaamova-backend.md",
        content: str = "Backend for Kaamova, a platform for job seekers",
        source_path: str = "D:/new-project/kaamova-backend/README.md",
    ) -> Document:
        return Document.create(title=title, content=content, source_path=source_path)

    return _make
