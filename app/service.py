"""Conversation logic: build a draft, decide what to ask next, answer payment questions."""
from __future__ import annotations

import datetime as dt
import difflib

from . import i18n, llm, parser
from . import lexicon as L
from .models import Draft, ParseRequest
from .store import get_store, now_iso, view

FIELDS = ("customer", "work", "amount", "advance", "deadline")
OPTIONAL = ("advance", "deadline")


def _clean(draft: Draft) -> None:
    for f in ("customer", "work"):
        v = getattr(draft, f)
        if isinstance(v, str):
            setattr(draft, f, v.strip() or None)


def _known(d: Draft, field: str) -> bool:
    if field == "customer":
        return bool(d.customer)
    if field == "work":
        return bool(d.work)
    if field == "amount":
        return bool(d.amount)
    if field == "advance":
        return d.advance is not None
    return d.deadline_text is not None or d.deadline_date is not None


def apply_found(d: Draft, found: dict, overwrite: bool) -> None:
    """Copy parsed values into the draft. Spoken corrections overwrite; answers only fill gaps."""
    changed_money = False
    for key, val in found.items():
        if key == "language":
            d.language = val
            continue
        if key == "deadline_date":
            continue
        if not overwrite and _known(d, "deadline" if key == "deadline_text" else key):
            continue
        if key == "deadline_text":
            d.deadline_text = val
            d.deadline_date = found.get("deadline_date")
        else:
            setattr(d, key, val)
            changed_money = changed_money or key in ("amount", "advance")
    if changed_money and "pending" not in found:
        d.pending = None       # derived value, recompute from the new numbers


def finalize(d: Draft, lang: str) -> dict:
    """Derive pending, check for problems, and decide the next question."""
    _clean(d)
    warnings: list[str] = []
    a, adv, p = d.amount, d.advance, d.pending
    if a is not None and adv is not None:
        calc = a - adv
        if p is not None and calc >= 0 and p != calc:
            warnings.append("mismatch")
        d.pending = max(calc, 0)
        if adv > a:
            warnings.append("advance_gt_amount")
    elif a is not None and adv is None and p is not None and p <= a:
        d.advance, d.pending = a - p, p
    elif a is None and adv is not None and p is not None:
        d.amount, d.pending = adv + p, p
    if d.amount:
        if d.amount < 100:
            warnings.append("amount_small")
        elif d.amount > 1_000_000:
            warnings.append("amount_large")

    question = None
    for field in FIELDS:
        if not _known(d, field):
            question = {"field": field, "text": i18n.question(field, lang),
                        "manual": d.asked.get(field, 0) >= 2, "optional": field in OPTIONAL}
            break
    ready = question is None
    return {
        "draft": d.model_dump(),
        "question": question,
        "ready": ready,
        "readback": i18n.readback(d, lang) if ready else None,
        "warnings": [{"code": w, "text": i18n.warning(w, lang)} for w in warnings],
        "deadline_display": i18n.deadline_display(d.deadline_date, d.deadline_text, lang),
        "language": lang,
    }


def _merge_llm(found: dict, ai: dict, text: str) -> dict:
    merged = dict(found)
    for key in ("customer", "work", "amount", "advance", "pending", "language"):
        if key in ai:
            merged[key] = ai[key]
    if ai.get("deadline"):
        label, iso = parser.parse_deadline(ai["deadline"])
        if label:
            merged["deadline_text"], merged["deadline_date"] = label, iso
    return merged


def handle_parse(req: ParseRequest) -> dict:
    d = req.draft or Draft()
    text = (req.text or "").strip()
    lang = parser.detect_language(text) if text else None
    lang = lang or d.language or req.lang_hint or "en"
    if lang not in i18n.LANGS:
        lang = "en"
    mode = "ai" if llm.enabled() else "basic"

    if text:
        if req.asking in FIELDS:
            found = parser.parse_answer(req.asking, text)
            extras = parser.parse_utterance(text)
            for key, val in extras.items():          # things the worker volunteered
                if key in ("customer", "work"):
                    continue
                found.setdefault(key, val)
            if not _field_found(req.asking, found):
                d.asked[req.asking] = d.asked.get(req.asking, 0) + 1
            apply_found(d, found, overwrite=False)
            if _field_found(req.asking, found):      # the answer itself always wins
                apply_found(d, {k: v for k, v in found.items() if _belongs(req.asking, k)}, True)
        else:
            found = parser.parse_utterance(text)
            ai = llm.extract(text) if mode == "ai" else None
            if ai:
                found = _merge_llm(found, ai, text)
            elif mode == "ai":
                mode = "basic"                      # provider failed, rules were used
            apply_found(d, found, overwrite=True)
        d.language = lang
    result = finalize(d, lang)
    result["mode"] = mode
    return result


def _belongs(field: str, key: str) -> bool:
    return key == field or (field == "deadline" and key in ("deadline_text", "deadline_date"))


def _field_found(field: str, found: dict) -> bool:
    if field == "deadline":
        return "deadline_text" in found
    return field in found and (field != "amount" or bool(found[field]))


# --- "how much does Ravi owe me?" -----------------------------------------

def _match_customers(low: list[str], recs: list[dict]) -> list[str]:
    names = list(dict.fromkeys(r["customer"] for r in recs))
    hits = []
    for name in names:
        parts = name.lower().split()
        for tok in low:
            if len(tok) < 3:
                continue
            if any(tok == p or (len(p) >= 4 and difflib.SequenceMatcher(None, tok, p).ratio() >= 0.8)
                   for p in parts):
                hits.append(name)
                break
    return hits


def handle_ask(text: str, recs: list[dict], lang_hint: str | None) -> dict:
    lang = parser.detect_language(text) or lang_hint or "en"
    if lang not in i18n.LANGS:
        lang = "en"
    views = [view(r) for r in recs]
    A = i18n.ASK

    def say(key: str, **kw) -> str:
        return i18n.pick(A[key], lang).format(**kw)

    if not views:
        return {"answer": say("no_records"), "intent": "empty", "language": lang}

    _, low = parser.tokenize(text)
    customers = _match_customers(low, views)
    nums = [n for n in parser.find_numbers(low) if n.value > 0]
    wants_paid = any(t in L.PAID for t in low) or any(s in text for s in L.PAID_NATIVE)
    wants_all = any(t in L.ALL_WORDS for t in low)

    if customers and nums and wants_paid and not wants_all:
        name = customers[0]
        paid = nums[0].value
        open_recs = [r for r in views if r["customer"] == name and r["pending"] > 0]
        if not open_recs:
            return {"answer": say("settled", name=name), "intent": "settled", "language": lang}
        target = open_recs[0]                          # newest job with money still due
        updated = _add_payment(target["id"], paid)
        pending = view(updated)["pending"] if updated else target["pending"]
        key = "paid_full" if pending == 0 else "paid_note"
        return {"answer": say(key, name=name, paid=i18n.inr(paid), amount=i18n.inr(pending)),
                "intent": "payment", "language": lang, "record_id": target["id"]}

    if customers and not wants_all:
        name = customers[0]
        mine = [r for r in views if r["customer"] == name and r["pending"] > 0]
        if not mine:
            return {"answer": say("settled", name=name), "intent": "settled", "language": lang}
        total = sum(r["pending"] for r in mine)
        if len(mine) == 1:
            ans = say("owed_one", name=name, amount=i18n.inr(total), work=mine[0]["work"])
        else:
            ans = say("owed_many", name=name, amount=i18n.inr(total), n=len(mine))
        return {"answer": ans, "intent": "owed", "language": lang}

    if not customers and not wants_all and _names_someone_unknown(low):
        names = ", ".join(dict.fromkeys(r["customer"] for r in views))
        return {"answer": say("not_found", names=names), "intent": "not_found", "language": lang}

    owing: dict[str, int] = {}
    for r in views:
        if r["pending"] > 0:
            owing[r["customer"]] = owing.get(r["customer"], 0) + r["pending"]
    if not owing:
        return {"answer": say("none_pending"), "intent": "none", "language": lang}
    items = sorted(owing.items(), key=lambda kv: -kv[1])[:5]
    listing = ", ".join(f"{n} {i18n.inr(v)}" for n, v in items) + "."
    return {"answer": say("total", amount=i18n.inr(sum(owing.values())), list=listing),
            "intent": "total", "language": lang}


QUERY_WORDS = {
    "owe", "owes", "much", "does", "what", "pending", "balance", "paid", "from", "kitna",
    "evlo", "baaki", "how", "many", "money", "give", "gives", "tell", "show", "list",
    "still", "left", "remaining", "payment", "payments",
}


def _names_someone_unknown(low: list[str]) -> bool:
    """True when the question seems to name a person we have no record for."""
    return any(len(t) >= 3 and parser._valid_name(t) and t not in L.EN_HINTS
               and t not in QUERY_WORDS for t in low)


def _add_payment(rid: str, amount: int) -> dict | None:
    def fn(rec: dict) -> None:
        rec.setdefault("payments", []).append({"amount": amount, "at": now_iso()})
    return get_store().mutate(rid, fn)


def demo_records() -> list[dict]:
    today = parser.today_ist()
    nxt = lambda wd: (today + dt.timedelta(days=(wd - today.weekday()) % 7 or 7)).isoformat()  # noqa: E731
    return [
        {"customer": "Ravi", "work": "Electrical wiring", "amount": 4500, "advance": 1500,
         "deadline_text": "Saturday", "deadline_date": nxt(5), "language": "ta",
         "worker_name": "Demo electrician", "status": "confirmed", "notes": None,
         "transcript": "Ravi veetla wiring work 4500 rupees, advance 1500 kuduthutaru. Saturday work mudikkanum."},
        {"customer": "Suresh", "work": "Painting", "amount": 4500, "advance": 2000,
         "deadline_text": "Monday", "deadline_date": nxt(0), "language": "hi",
         "worker_name": "Demo electrician", "status": "waiting", "notes": None,
         "transcript": "Suresh ke ghar paint ka kaam, saadhe chaar hazaar rupaye, do hazaar advance diya."},
        {"customer": "Anita", "work": "Plumbing", "amount": 3200, "advance": 0,
         "deadline_text": "Tomorrow", "deadline_date": (today + dt.timedelta(days=1)).isoformat(),
         "language": "en", "worker_name": "Demo electrician", "status": "waiting", "notes": None,
         "transcript": "Plumbing work at Anita's house, three thousand two hundred rupees, no advance."},
    ]
