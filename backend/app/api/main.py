"""Apodix API: photograph a receipt, get its fields with a confidence per field, review, keep.

    GET    /health                      liveness and the configured pipeline (no token)
    POST   /v1/receipts                 upload a photo (multipart "photo"): read, check, store
    GET    /v1/receipts                 the receipts, newest first
    GET    /v1/receipts/{id}            one receipt: fields, confidence, reasons, warnings
    GET    /v1/receipts/{id}/photo      the stored photo (re-encoded, no metadata)
    PATCH  /v1/receipts/{id}            correct fields and/or approve
    DELETE /v1/receipts/{id}

Run:  APODIX_API_TOKEN=... APODIX_HOST=<WireGuard address> python -m app.api
"""

from __future__ import annotations

import hashlib
import secrets
import uuid
from datetime import datetime
from typing import Annotated, Any

from fastapi import Depends, FastAPI, File, HTTPException, Response, UploadFile, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import select

from app.api.db import Receipt, make_session_factory
from app.api.reader import Reader, clean_photo, ocr_is_independent
from app.api.settings import Settings
from app.pipeline.confidence import ConfidenceReport, assess
from app.schemas import CheckedExtraction, ReceiptExtraction

bearer = HTTPBearer(auto_error=False)


class FieldConfidenceOut(BaseModel):
    score: float
    reasons: list[str]


class ReceiptOut(BaseModel):
    id: str
    created_at: datetime
    status: str = Field(description="needs_review (a field is uncertain) or approved (checks passed or user approved)")
    needs_review: bool
    review_fields: list[str]
    warnings: list[str]
    fields: dict[str, Any] | None = Field(description="the receipt now: the reading plus the user's corrections")
    read: dict[str, Any] | None = Field(description="what the pipeline read, unchanged")
    confidence: dict[str, FieldConfidenceOut]
    error: str | None
    timings: dict[str, float]


class ReceiptSummary(BaseModel):
    id: str
    created_at: datetime
    status: str
    merchant_name: str | None
    issue_date: str | None
    total: float | None


class ReceiptPatch(BaseModel):
    fields: dict[str, Any] = Field(default_factory=dict, description="fields to change; null clears one")
    approve: bool = False


def _confidence(report: ConfidenceReport | None) -> dict[str, Any]:
    return {n: {"score": fc.score, "reasons": fc.reasons} for n, fc in report.fields.items()} if report else {}


def _out(r: Receipt) -> ReceiptOut:
    return ReceiptOut(id=r.id, created_at=r.created_at, status=r.status, needs_review=r.needs_review,
                      review_fields=r.review_fields, warnings=r.warnings, fields=r.corrected or r.extraction,
                      read=r.extraction, confidence=r.confidence, error=r.error, timings=r.timings)


def create_app(settings: Settings | None = None, reader: Reader | None = None) -> FastAPI:
    settings = settings or Settings()
    settings.image_dir.mkdir(parents=True, exist_ok=True)
    if settings.db_url.startswith("sqlite:///"):
        from pathlib import Path

        Path(settings.db_url.removeprefix("sqlite:///")).parent.mkdir(parents=True, exist_ok=True)
    sessions = make_session_factory(settings.db_url)
    reader = reader or Reader(settings)
    app = FastAPI(title="Apodix", version="2.0.0-alpha", summary="Greek receipts, read on your own machine")

    def authorised(creds: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> None:
        token = settings.api_token.get_secret_value()
        if creds is None or not secrets.compare_digest(creds.credentials.encode(), token.encode()):
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "missing or wrong token",
                                headers={"WWW-Authenticate": "Bearer"})

    def get(receipt_id: str) -> Receipt:
        with sessions() as db:
            r = db.get(Receipt, receipt_id)
        if r is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "no such receipt")
        return r

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {"status": "ok", "pipeline": reader.describe()}

    @app.post("/v1/receipts", status_code=status.HTTP_201_CREATED, dependencies=[Depends(authorised)])
    def upload(photo: Annotated[UploadFile, File(description="a photo of one receipt")]) -> ReceiptOut:
        limit = int(settings.max_upload_mb * 1024 * 1024)
        raw = photo.file.read(limit + 1)
        if len(raw) > limit:
            raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, f"photo larger than {settings.max_upload_mb} MB")
        try:
            clean = clean_photo(raw)
        except ValueError as exc:
            raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "not an image") from exc
        try:
            result, report, timings = reader.read(clean)
        except Exception as exc:  # the model server is down or the OCR failed: nothing is stored
            raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, f"reading failed: {type(exc).__name__}") from exc
        rid = uuid.uuid4().hex
        (settings.image_dir / f"{rid}.jpg").write_bytes(clean)
        needs_review = report.needs_review if report else True
        r = Receipt(id=rid, image_sha256=hashlib.sha256(clean).hexdigest(),
                    extraction=result.extraction.model_dump(mode="json") if result.extraction else None,
                    confidence=_confidence(report), needs_review=needs_review,
                    review_fields=report.review_fields if report else [], warnings=report.warnings if report else [],
                    status="needs_review" if needs_review else "approved", error=result.error,
                    ocr_text=result.evidence_text or result.ocr_text, pipeline=reader.describe(), timings=timings)
        with sessions() as db:
            db.add(r)
            db.commit()
        return _out(r)

    @app.get("/v1/receipts", dependencies=[Depends(authorised)])
    def receipts(limit: int = 100) -> list[ReceiptSummary]:
        with sessions() as db:
            rows = db.scalars(select(Receipt).order_by(Receipt.created_at.desc()).limit(min(limit, 500))).all()
        out = []
        for r in rows:
            f = r.corrected or r.extraction or {}
            out.append(ReceiptSummary(id=r.id, created_at=r.created_at, status=r.status,
                                      merchant_name=f.get("merchant_name"), issue_date=f.get("issue_date"),
                                      total=f.get("total")))
        return out

    @app.get("/v1/receipts/{receipt_id}", dependencies=[Depends(authorised)])
    def receipt(receipt_id: str) -> ReceiptOut:
        return _out(get(receipt_id))

    @app.get("/v1/receipts/{receipt_id}/photo", dependencies=[Depends(authorised)])
    def receipt_photo(receipt_id: str) -> Response:
        get(receipt_id)
        path = settings.image_dir / f"{receipt_id}.jpg"
        if not path.exists():
            raise HTTPException(status.HTTP_404_NOT_FOUND, "photo not stored")
        return Response(path.read_bytes(), media_type="image/jpeg")

    @app.patch("/v1/receipts/{receipt_id}", dependencies=[Depends(authorised)])
    def correct(receipt_id: str, patch: ReceiptPatch) -> ReceiptOut:
        r = get(receipt_id)
        try:
            # Only what the person typed is checked (a time and ΜΑΡΚ that can exist) and normalised (9:05 -> 09:05);
            # the rest of a stored reading is taken as it is.
            typed = CheckedExtraction.model_validate(patch.fields).model_dump(mode="json")
            merged = {**(r.corrected or r.extraction or {}), **patch.fields,
                      **{k: typed[k] for k in patch.fields if k in typed}}
            extraction = ReceiptExtraction.model_validate(merged)
        except ValidationError as exc:
            detail = exc.errors(include_url=False, include_context=False)  # the context holds exceptions, not JSON
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail) from exc
        # The checks run again on the corrected receipt.
        report = assess(extraction, ocr_text=r.ocr_text, ocr_independent=ocr_is_independent(r.pipeline))
        if patch.fields:
            r.corrected = extraction.model_dump(mode="json")
        r.confidence, r.review_fields, r.warnings = _confidence(report), report.review_fields, report.warnings
        r.needs_review = report.needs_review and not patch.approve
        r.status = "needs_review" if r.needs_review else "approved"
        with sessions() as db:
            db.merge(r)
            db.commit()
        return _out(r)

    @app.delete("/v1/receipts/{receipt_id}", status_code=status.HTTP_204_NO_CONTENT,
                dependencies=[Depends(authorised)])
    def delete(receipt_id: str) -> Response:
        r = get(receipt_id)
        with sessions() as db:
            db.delete(db.get(Receipt, r.id))
            db.commit()
        (settings.image_dir / f"{receipt_id}.jpg").unlink(missing_ok=True)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return app
