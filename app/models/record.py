from datetime import UTC, datetime
from uuid import UUID

from pydantic import BaseModel, Field


class CreateRecordRequest(BaseModel):
    """Empty request model kept for forward-compatible API evolution."""


class Record(BaseModel):
    id: UUID
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class CreateRecordResponse(Record):
    pass


class GetRecordResponse(Record):
    pass
