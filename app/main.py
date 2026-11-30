"""VoiceProof API and static front end.

Runs with no API keys: speech comes from the browser, understanding from the
rule-based parser. Set a key (see .env.example) to add the optional AI mode.
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import llm, service
from .models import (AskRequest, CreateRecord, LookupRequest, ParseRequest, PaymentRequest,
                     RespondRequest)
from .store import ID_RE, get_store, now_iso, public_view, view

STATIC = Path(__file__).parent / "static"
app = FastAPI(title="VoiceProof", docs_url="/api/docs", redoc_url=None)
NO_CACHE = {"Cache-Control": "no-store"}


def _mode() -> str:
    return "ai" if llm.enabled() else "basic"


@app.get("/health")
def health() -> dict:
    return {"ok": True, "mode": _mode()}


@app.get("/api/config")
def config() -> dict:
    return {"mode": _mode(), "provider": llm.provider()}


@app.post("/api/parse")
def parse(req: ParseRequest) -> dict:
    return service.handle_parse(req)


@app.post("/api/records")
def create_record(body: CreateRecord) -> dict:
    data = body.model_dump()
    data["advance"] = data["advance"] or 0
    data["language"] = data["language"] if data["language"] in ("en", "ta", "hi") else "en"
    return view(get_store().create(data))


@app.post("/api/records/lookup")
def lookup(body: LookupRequest) -> list[dict]:
    """A worker's own records. The browser keeps the ids, so nobody can list everyone's."""
    return [view(r) for r in get_store().get_many(body.ids)]


@app.post("/api/records/{rid}/payments")
def add_payment(rid: str, body: PaymentRequest) -> dict:
    rec = get_store().get(rid)
    if not rec:
        raise HTTPException(404, "Record not found")
    updated = service._add_payment(rid, body.amount)
    return view(updated)


@app.post("/api/ask")
def ask(body: AskRequest) -> dict:
    return service.handle_ask(body.text, get_store().get_many(body.ids), body.lang_hint)


@app.post("/api/demo")
def demo() -> list[dict]:
    store = get_store()
    out = []
    for data in service.demo_records():
        status = data.pop("status")
        rec = store.create(data)
        if status != "waiting":
            rec = store.mutate(rec["id"], lambda r, s=status: r.update(
                status=s, responded_at=now_iso())) or rec
        out.append(view(rec))
    return out


@app.get("/api/public/{rid}")
def public(rid: str) -> dict:
    rec = get_store().get(rid)
    if not rec:
        raise HTTPException(404, "This link is not valid")
    return public_view(rec)


@app.post("/api/public/{rid}/respond")
def respond(rid: str, body: RespondRequest) -> dict:
    store = get_store()
    rec = store.get(rid)
    if not rec:
        raise HTTPException(404, "This link is not valid")
    if rec["status"] != "waiting":
        raise HTTPException(409, "This agreement was already answered")

    def fn(r: dict) -> None:
        r["status"] = "confirmed" if body.action == "confirm" else "disputed"
        r["responded_at"] = now_iso()
        if body.action == "dispute" and body.note:
            r["dispute_note"] = body.note.strip()

    return public_view(store.mutate(rid, fn))


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html", headers=NO_CACHE)


@app.get("/c/{rid}")
def customer_page(rid: str) -> FileResponse:
    if not ID_RE.match(rid):
        raise HTTPException(404, "This link is not valid")
    return FileResponse(STATIC / "customer.html", headers=NO_CACHE)


app.mount("/static", StaticFiles(directory=STATIC), name="static")
