from __future__ import annotations

from functools import lru_cache
from uuid import UUID, uuid4

from google.api_core.exceptions import GoogleAPICallError
from google.cloud import firestore

from app.core.config import Settings, get_settings
from app.models.record import Record


class RecordNotFoundError(Exception):
    """Raised when a record does not exist."""


class RepositoryError(Exception):
    """Raised when the Firestore backend cannot satisfy a request."""


class FirestoreRepository:
    def __init__(self, settings: Settings, client: firestore.Client | None = None) -> None:
        self._settings = settings
        self._client = client or firestore.Client(
            project=settings.google_cloud_project or None,
            database=settings.firestore_database,
        )
        self._collection = self._client.collection(settings.firestore_collection)

    def create_record(self) -> Record:
        record = Record(id=uuid4())
        document = self._collection.document(str(record.id))

        try:
            document.set(record.model_dump(mode="json"))
        except GoogleAPICallError as exc:
            raise RepositoryError("Failed to create Firestore document") from exc

        return record

    def get_record(self, record_id: UUID) -> Record:
        document = self._collection.document(str(record_id))

        try:
            snapshot = document.get()
        except GoogleAPICallError as exc:
            raise RepositoryError("Failed to fetch Firestore document") from exc

        if not snapshot.exists:
            raise RecordNotFoundError(f"Record '{record_id}' was not found")

        data = snapshot.to_dict() or {}

        try:
            return Record.model_validate(data)
        except Exception as exc:  # pragma: no cover - defensive against malformed backend data
            raise RepositoryError("Firestore returned an invalid document shape") from exc


@lru_cache
def get_firestore_repository() -> FirestoreRepository:
    return FirestoreRepository(settings=get_settings())
