import hashlib
import uuid
from datetime import UTC, datetime

from pydantic import BaseModel, ConfigDict, Field


class Document(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str = Field(min_length=1)
    title: str = Field(min_length=1, max_length=255)
    source_path: str = Field(min_length=1)
    content: str = Field(min_length=1)
    content_hash: str = Field(min_length=64, max_length=64)
    created_at: datetime

    @classmethod
    def create(cls, *, title: str, content: str, source_path: str) -> "Document":
        return cls(
            id=uuid.uuid4().hex[:12],
            title=title,
            source_path=source_path,
            content=content,
            content_hash=hashlib.sha256(content.encode("utf-8")).hexdigest(),
            created_at=datetime.now(UTC),
        )

    @property
    def size_chars(self) -> int:
        return len(self.content)
