from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.concurrency import run_in_threadpool

from app.models.record import CreateRecordRequest, CreateRecordResponse, GetRecordResponse
from app.services.firestore_repository import (
    FirestoreRepository,
    RecordNotFoundError,
    RepositoryError,
    get_firestore_repository,
)

router = APIRouter()
RepositoryDependency = Annotated[FirestoreRepository, Depends(get_firestore_repository)]


@router.get("/healthz", tags=["health"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post(
    "/v1/records",
    response_model=CreateRecordResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["records"],
)
async def create_record(
    _: CreateRecordRequest,
    repository: RepositoryDependency,
) -> CreateRecordResponse:
    try:
        record = await run_in_threadpool(repository.create_record)
    except RepositoryError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Firestore backend unavailable",
        ) from exc

    return CreateRecordResponse(**record.model_dump())


@router.get("/v1/records/{record_id}", response_model=GetRecordResponse, tags=["records"])
async def get_record(
    record_id: UUID,
    repository: RepositoryDependency,
) -> GetRecordResponse:
    try:
        record = await run_in_threadpool(repository.get_record, record_id)
    except RecordNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found",
        ) from exc
    except RepositoryError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Firestore backend unavailable",
        ) from exc

    return GetRecordResponse(**record.model_dump())
