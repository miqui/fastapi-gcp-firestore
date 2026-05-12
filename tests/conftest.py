from collections.abc import Generator
from datetime import UTC, datetime
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.models.record import Record
from app.services.firestore_repository import (
    RecordNotFoundError,
    RepositoryError,
    get_firestore_repository,
)


class StubRepository:
    def __init__(self) -> None:
        self.created_record = Record(
            id=UUID("12345678-1234-5678-1234-567812345678"),
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
        )
        self.records: dict[UUID, Record] = {self.created_record.id: self.created_record}
        self.fail_create = False
        self.fail_get = False

    def create_record(self) -> Record:
        if self.fail_create:
            raise RepositoryError("create failed")
        return self.created_record

    def get_record(self, record_id: UUID) -> Record:
        if self.fail_get:
            raise RepositoryError("get failed")
        try:
            return self.records[record_id]
        except KeyError as exc:
            raise RecordNotFoundError(str(record_id)) from exc


@pytest.fixture
def stub_repository() -> StubRepository:
    return StubRepository()


@pytest.fixture
def client(stub_repository: StubRepository) -> Generator[TestClient, None, None]:
    app = create_app()
    app.dependency_overrides[get_firestore_repository] = lambda: stub_repository

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
