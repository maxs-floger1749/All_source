from datetime import datetime, timezone
from enum import Enum
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field


class SourceKind(str, Enum):
    open_web = "open_web"
    document = "document"
    public_dataset = "public_dataset"
    authorized_archive = "authorized_archive"


class SourceStatus(str, Enum):
    unreviewed = "unreviewed"
    reviewed = "reviewed"
    rejected = "rejected"


class SourceCreate(BaseModel):
    title: str = Field(min_length=2, max_length=240)
    uri: str | None = Field(default=None, max_length=2000)
    kind: SourceKind
    description: str | None = Field(default=None, max_length=4000)


class SourceRecord(SourceCreate):
    id: UUID
    status: SourceStatus = SourceStatus.unreviewed
    created_at: datetime


app = FastAPI(
    title="All-Source / ЕИП API",
    version="0.1.0",
    description="API для документальной аналитики и управления происхождением данных.",
)

_sources: dict[UUID, SourceRecord] = {}


@app.get("/health", tags=["Система"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "all-source-eip-api"}


@app.get("/api/v1/sources", response_model=list[SourceRecord], tags=["Источники"])
def list_sources(
    q: Annotated[str | None, Query(max_length=240)] = None,
) -> list[SourceRecord]:
    records = list(_sources.values())
    if q:
        needle = q.casefold()
        records = [
            item for item in records
            if needle in item.title.casefold()
            or needle in (item.description or "").casefold()
        ]
    return sorted(records, key=lambda item: item.created_at, reverse=True)


@app.post("/api/v1/sources", response_model=SourceRecord, status_code=201, tags=["Источники"])
def create_source(payload: SourceCreate) -> SourceRecord:
    record = SourceRecord(
        **payload.model_dump(),
        id=uuid4(),
        status=SourceStatus.unreviewed,
        created_at=datetime.now(timezone.utc),
    )
    _sources[record.id] = record
    return record


@app.get("/api/v1/sources/{source_id}", response_model=SourceRecord, tags=["Источники"])
def get_source(source_id: UUID) -> SourceRecord:
    record = _sources.get(source_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Источник не найден")
    return record
