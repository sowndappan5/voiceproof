from __future__ import annotations

from pydantic import BaseModel, Field


class Draft(BaseModel):
    """A work agreement being built up from one or more spoken sentences.

    None means "not known yet". deadline_text == "" means "the worker said there is
    no deadline", which is different from not having been asked.
    """
    customer: str | None = Field(default=None, max_length=120)
    work: str | None = Field(default=None, max_length=120)
    amount: int | None = Field(default=None, ge=0, le=100_000_000)
    advance: int | None = Field(default=None, ge=0, le=100_000_000)
    pending: int | None = Field(default=None, ge=0, le=100_000_000)
    deadline_text: str | None = Field(default=None, max_length=60)
    deadline_date: str | None = Field(default=None, max_length=10)
    notes: str | None = Field(default=None, max_length=300)
    language: str | None = Field(default=None, max_length=2)
    asked: dict[str, int] = Field(default_factory=dict)


class ParseRequest(BaseModel):
    text: str = Field(default="", max_length=2000)
    asking: str | None = Field(default=None, max_length=20)
    draft: Draft | None = None
    lang_hint: str | None = Field(default=None, max_length=2)


class CreateRecord(BaseModel):
    customer: str = Field(min_length=1, max_length=120)
    work: str = Field(min_length=1, max_length=120)
    amount: int = Field(ge=1, le=100_000_000)
    advance: int | None = Field(default=0, ge=0, le=100_000_000)
    deadline_text: str | None = Field(default=None, max_length=60)
    deadline_date: str | None = Field(default=None, max_length=10)
    notes: str | None = Field(default=None, max_length=300)
    language: str | None = Field(default="en", max_length=2)
    worker_name: str | None = Field(default=None, max_length=80)
    transcript: str | None = Field(default=None, max_length=2000)


class AskRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)
    ids: list[str] = Field(default_factory=list, max_length=200)
    lang_hint: str | None = Field(default=None, max_length=2)


class LookupRequest(BaseModel):
    ids: list[str] = Field(default_factory=list, max_length=200)


class PaymentRequest(BaseModel):
    amount: int = Field(ge=1, le=100_000_000)


class RespondRequest(BaseModel):
    action: str = Field(pattern="^(confirm|dispute)$")
    note: str | None = Field(default=None, max_length=300)
