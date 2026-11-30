"""Optional AI upgrade. The app works fully without it.

Set ANTHROPIC_API_KEY or OPENAI_API_KEY (see .env.example) and the first sentence a
worker speaks is also read by an LLM, which copes better with unusual phrasing and
heavy code-mixing. If the key is missing or the call fails, the rule-based parser in
parser.py is used instead, so a provider outage never blocks a worker.
"""
from __future__ import annotations

import json
import logging
import os
import re

import httpx

log = logging.getLogger("voiceproof.llm")

SYSTEM = (
    "You extract a work agreement from what an Indian tradesperson said. The speech may "
    "mix Tamil, Hindi and English, in Latin or native script. Reply with ONLY a JSON "
    'object with keys: "customer" (string or null), "work" (short English job label or '
    'null), "amount" (agreed total in rupees, number or null), "advance" (advance already '
    'paid, number or null, use 0 if they say there was none), "pending" (balance left, '
    'number or null), "deadline" (the spoken deadline phrase, string or null), '
    '"language" ("en", "ta", "hi" or null). Use null whenever something was not said. '
    "Never guess or invent a value."
)


def provider() -> str | None:
    if os.environ.get("ANTHROPIC_API_KEY", "").strip():
        return "anthropic"
    if os.environ.get("OPENAI_API_KEY", "").strip():
        return "openai"
    return None


def enabled() -> bool:
    return provider() is not None


def coerce(raw: str) -> dict | None:
    """Pull a clean field dict out of whatever text the model returned."""
    m = re.search(r"\{.*\}", raw or "", re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(0))
    except ValueError:
        return None
    if not isinstance(data, dict):
        return None
    out: dict = {}
    for key in ("customer", "work", "deadline"):
        v = data.get(key)
        if isinstance(v, str) and v.strip():
            out[key] = v.strip()[:120]
    for key in ("amount", "advance", "pending"):
        v = data.get(key)
        if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 100_000_000:
            out[key] = int(round(v))
    if data.get("language") in ("en", "ta", "hi"):
        out["language"] = data["language"]
    return out


def extract(text: str) -> dict | None:
    """Return extracted fields, or None if the AI mode is off or the call failed."""
    which = provider()
    if not which:
        return None
    try:
        with httpx.Client(timeout=12) as client:
            if which == "anthropic":
                resp = client.post(
                    os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com") + "/v1/messages",
                    headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"].strip(),
                             "anthropic-version": "2023-06-01"},
                    json={"model": os.environ.get("LLM_MODEL", "claude-haiku-5-5"),
                          "max_tokens": 400, "system": SYSTEM,
                          "messages": [{"role": "user", "content": text}]},
                )
                resp.raise_for_status()
                return coerce(resp.json()["content"][0]["text"])
            resp = client.post(
                os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1") + "/chat/completions",
                headers={"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"].strip()},
                json={"model": os.environ.get("LLM_MODEL", "gpt-4o-mini"),
                      "response_format": {"type": "json_object"},
                      "messages": [{"role": "system", "content": SYSTEM},
                                   {"role": "user", "content": text}]},
            )
            resp.raise_for_status()
            return coerce(resp.json()["choices"][0]["message"]["content"])
    except Exception as exc:  # noqa: BLE001 - any failure falls back to the rule parser
        log.warning("LLM call failed, using rule-based parser: %s", exc)
        return None
