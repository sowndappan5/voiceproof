"""A tiny JSON-file store. Good enough for a prototype; swap for a database later."""
from __future__ import annotations

import datetime as dt
import json
import logging
import os
import re
import threading
import uuid
from pathlib import Path
from typing import Callable

log = logging.getLogger("voiceproof.store")
ID_RE = re.compile(r"^[a-f0-9]{12}$")


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def view(rec: dict) -> dict:
    """Add the derived money fields to a stored record."""
    paid_extra = sum(p["amount"] for p in rec.get("payments", []))
    pending = max(rec["amount"] - (rec.get("advance") or 0) - paid_extra, 0)
    return {**rec, "pending": pending, "paid_total": (rec.get("advance") or 0) + paid_extra,
            "settled": pending == 0}


def public_view(rec: dict) -> dict:
    """What a customer may see: the agreement, never the worker's transcript."""
    v = view(rec)
    keys = ("id", "worker_name", "customer", "work", "amount", "advance", "pending",
            "deadline_text", "deadline_date", "language", "status", "created_at",
            "responded_at", "dispute_note")
    return {k: v.get(k) for k in keys}


class Store:
    def __init__(self, path: Path):
        self.path = path
        self.lock = threading.Lock()
        self.records: dict[str, dict] = {}
        self.persistent = True
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if self.path.exists():
                self.records = json.loads(self.path.read_text("utf-8"))
        except (OSError, ValueError) as exc:  # unwritable folder or damaged file
            log.warning("Falling back to in-memory storage: %s", exc)
            self.persistent = False

    def _save(self) -> None:
        if not self.persistent:
            return
        tmp = self.path.with_suffix(".tmp")
        try:
            tmp.write_text(json.dumps(self.records, ensure_ascii=False), "utf-8")
            os.replace(tmp, self.path)
        except OSError as exc:
            log.warning("Could not write %s, continuing in memory: %s", self.path, exc)
            self.persistent = False

    def create(self, data: dict) -> dict:
        with self.lock:
            rid = uuid.uuid4().hex[:12]
            rec = {"id": rid, "created_at": now_iso(), "status": "waiting",
                   "payments": [], **data}
            self.records[rid] = rec
            self._save()
            return dict(rec)

    def get(self, rid: str) -> dict | None:
        if not ID_RE.match(rid or ""):
            return None
        with self.lock:
            rec = self.records.get(rid)
            return json.loads(json.dumps(rec)) if rec else None

    def get_many(self, ids: list[str]) -> list[dict]:
        out = [self.get(i) for i in dict.fromkeys(ids)]
        return sorted((r for r in out if r), key=lambda r: r["created_at"], reverse=True)

    def mutate(self, rid: str, fn: Callable[[dict], None]) -> dict | None:
        if not ID_RE.match(rid or ""):
            return None
        with self.lock:
            rec = self.records.get(rid)
            if not rec:
                return None
            fn(rec)
            self._save()
            return json.loads(json.dumps(rec))


_store: Store | None = None


def get_store() -> Store:
    global _store
    if _store is None:
        _store = Store(Path(os.environ.get("DATA_DIR", "./data")) / "records.json")
    return _store
