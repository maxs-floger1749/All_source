from datetime import datetime
from typing import Annotated
from uuid import UUID
from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import or_, select, text
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import AuditEvent, Source, SourceKind, SourceStatus
class SourceCreate(BaseModel):
    title: str = Field(min_length=2, max_length=240)
    uri: str | None = Field(default=None, max_length=2000)
    kind: SourceKind
    description: str | None = Field(default=None, max_length=4000)
class SourceRecord(SourceCreate):
    id: UUID
    status: SourceStatus
    created_at: datetime
    model_config = {"from_attributes": True}
app = FastAPI(title="All-Source / ЕИП API", version="0.2.0", description="API для документальной аналитики, управления источниками и происхождением данных.")
@app.get("/health", tags=["Система"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "all-source-eip-api"}
@app.get("/health/ready", tags=["Система"])
def readiness(db: Annotated[Session, Depends(get_db)]) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ready", "database": "ok"}
@app.get("/api/v1/sources", response_model=list[SourceRecord], tags=["Источники"])
def list_sources(db: Annotated[Session, Depends(get_db)], q: Annotated[str | None, Query(max_length=240)] = None) -> list[Source]:
    statement = select(Source)
    if q:
        pattern = f"%{q}%"
        statement = statement.where(or_(Source.title.ilike(pattern), Source.description.ilike(pattern)))
    return list(db.scalars(statement.order_by(Source.created_at.desc())).all())
@app.post("/api/v1/sources", response_model=SourceRecord, status_code=201, tags=["Источники"])
def create_source(payload: SourceCreate, db: Annotated[Session, Depends(get_db)]) -> Source:
    record = Source(**payload.model_dump(), status=SourceStatus.unreviewed)
    db.add(record)
    db.flush()
    db.add(AuditEvent(action="source.created", object_type="source", object_id=str(record.id), details=record.title))
    db.commit()
    db.refresh(record)
    return record
@app.get("/api/v1/sources/{source_id}", response_model=SourceRecord, tags=["Источники"])
def get_source(source_id: UUID, db: Annotated[Session, Depends(get_db)]) -> Source:
    record = db.get(Source, source_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Источник не найден")
    return record
