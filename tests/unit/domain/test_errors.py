"""Unit tests for DocMind's error classes."""

import pytest

from docmind.domain.errors import (
    DocMindError,
    DocumentNotFoundError,
    DuplicateDocumentError,
    InvalidDocumentError,
)


@pytest.mark.parametrize(
    "error_class",
    [DocumentNotFoundError, InvalidDocumentError, DuplicateDocumentError],
)
def test_every_error_is_a_docmind_error(error_class: type[Exception]) -> None:
    assert issubclass(error_class, DocMindError)
