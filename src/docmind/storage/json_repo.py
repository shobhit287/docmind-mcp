import json
from pathlib import Path

from pydantic import TypeAdapter

from docmind.domain import Document

_DOCUMENTS = TypeAdapter(dict[str, Document])


class JsonDocumentRepository:
    """Stores all documents in one JSON file, keyed by id."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def add(self, document: Document) -> None:
        docs = self._load()
        docs[document.id] = document
        self._save(docs)

    def get(self, doc_id: str) -> Document | None:
        return self._load().get(doc_id)

    def get_by_hash(self, content_hash: str) -> Document | None:
        return next(
            (doc for doc in self._load().values() if doc.content_hash == content_hash),
            None,
        )

    def list_all(self) -> list[Document]:
        return sorted(self._load().values(), key=lambda doc: doc.created_at)

    def delete(self, doc_id: str) -> bool:
        docs = self._load()
        if doc_id not in docs:
            return False
        del docs[doc_id]
        self._save(docs)
        return True

    # ---------- file helpers ----------

    def _load(self) -> dict[str, Document]:
        if not self._path.exists():
            return {}
        return _DOCUMENTS.validate_json(self._path.read_bytes())

    def _save(self, docs: dict[str, Document]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        data = _DOCUMENTS.dump_python(docs, mode="json")
        text = json.dumps(data, indent=2, ensure_ascii=False)

        # Write to a temp file, then rename: the real file is never half-written.
        tmp_path = self._path.with_name(self._path.name + ".tmp")
        tmp_path.write_text(text, encoding="utf-8")
        tmp_path.replace(self._path)
