"""Rule-based understanding of a spoken work agreement.

No network, no API keys. Handles English, Tamil and Hindi (Latin or native script),
including code-mixed sentences and spoken number words. Everything it extracts is
read back to the worker for confirmation before anything is saved.
"""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass

from . import lexicon as L

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
WEEKDAYS_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

_DIGIT = re.compile(r"\d+(?:\.\d+)?$")
_SPLIT = re.compile(r"[\s,;:!?()\[\]\"“”|/।॥]+")
_PAT_FOR = re.compile(r"\b(?:customer|client|for|mr|mrs|ms|shri|sri|smt)\.?\s+([A-Za-z]{2,})", re.I)
_PAT_POSS = re.compile(
    r"\b([A-Za-z]{2,})['’]s\s+(?:house|home|shop|place|flat|office|site)\b", re.I
)


def today_ist() -> dt.date:
    return dt.datetime.now(IST).date()


# --- tokenising ------------------------------------------------------------

def tokenize(text: str) -> tuple[list[str], list[str]]:
    """Return (original-case tokens, lower-case tokens)."""
    t = text.replace("₹", " ₹ ")
    t = re.sub(r"(?<=\d),(?=\d)", "", t)            # 4,500 -> 4500
    t = re.sub(r"(?<=\d)(?=[^\d\s.,])", " ", t)     # 4500rs -> 4500 rs, 5th -> 5 th
    t = re.sub(r"(?<=[^\d\s.,])(?=\d)", " ", t)     # rs4500 -> rs 4500
    raw = [x.strip(".'’-") for x in _SPLIT.split(t)]
    raw = [x for x in raw if x]
    return raw, [x.lower() for x in raw]


def detect_language(text: str) -> str | None:
    """'ta', 'hi', 'en' or None when there is not enough evidence."""
    if re.search(r"[஀-௿]", text):
        return "ta"
    if re.search(r"[ऀ-ॿ]", text):
        return "hi"
    _, low = tokenize(text)
    toks = set(low)
    ta, hi, en = len(toks & L.TA_HINTS), len(toks & L.HI_HINTS), len(toks & L.EN_HINTS)
    if ta > hi and ta > 0:
        return "ta"
    if hi > ta and hi > 0:
        return "hi"
    if ta == hi == 0 and en >= 2:
        return "en"
    return None


# --- numbers ---------------------------------------------------------------

@dataclass
class Num:
    value: int
    start: int  # token index (inclusive)
    end: int    # token index (exclusive)


def _is_word_num(t: str) -> bool:
    return t in L.SMALL or t in L.ABS or t in L.MULT or t in L.FRACTION or t in L.HALF


def _eval(toks: list[str]) -> int:
    total, cur, half = 0.0, 0.0, False
    for t in toks:
        if _DIGIT.match(t):
            cur += float(t)
        elif t in L.JOINERS:
            continue
        elif t in L.HALF:
            half = True
        elif t in L.FRACTION:
            cur += L.FRACTION[t]
        elif t in L.SMALL:
            cur += L.SMALL[t] + (0.5 if half else 0)
            half = False
        elif t in L.ABS:
            if L.ABS[t] >= 1000:
                total += L.ABS[t]
            else:
                cur += L.ABS[t]
        elif t in L.MULT:
            m = L.MULT[t]
            if m == 100:
                cur = (cur or 1) * 100
            else:
                total += (cur or 1) * m
                cur = 0.0
    return int(round(total + cur))


def find_numbers(tokens: list[str]) -> list[Num]:
    """Find every number in a token list, written as digits or as words."""
    nums: list[Num] = []
    n, i = len(tokens), 0
    while i < n:
        tok = tokens[i]
        if _DIGIT.match(tok):
            if len(tok) >= 9 and "." not in tok:   # phone number / id, not money
                i += 1
                continue
            j = i + 1
            if j < n and tokens[j] in L.MULT:      # "4.5 thousand", "2 lakh", "4k"
                j += 1
                while j < n and _is_word_num(tokens[j]) and tokens[j] not in L.AFTER_DIGIT_ONLY:
                    j += 1
            nums.append(Num(_eval(tokens[i:j]), i, j))
            i = j
        elif _is_word_num(tok) and tok not in L.AFTER_DIGIT_ONLY:
            j = i + 1
            while j < n:
                t = tokens[j]
                if _is_word_num(t) and t not in L.AFTER_DIGIT_ONLY:
                    j += 1
                elif t in L.JOINERS and j + 1 < n and _is_word_num(tokens[j + 1]):
                    j += 2
                else:
                    break
            nums.append(Num(_eval(tokens[i:j]), i, j))
            i = j
        else:
            i += 1
    return nums


def _dateish(tokens: list[str], num: Num) -> bool:
    """True when a number is a day count, ordinal, clock time or percentage."""
    nxt = tokens[num.end] if num.end < len(tokens) else ""
    prv = tokens[num.start - 1] if num.start > 0 else ""
    return (nxt in L.DAY_UNITS or nxt in L.ORDINAL or nxt in L.TIME_WORDS
            or nxt in L.MONTHS or prv in L.MONTHS)


def _has_native(tok: str, needles: tuple[str, ...]) -> bool:
    return any(s in tok for s in needles)


def _role(tok: str) -> str | None:
    if tok.startswith("advance") or tok in L.ADVANCE or _has_native(tok, L.ADVANCE_NATIVE):
        return "advance"
    if tok in L.PENDING or _has_native(tok, L.PENDING_NATIVE):
        return "pending"
    if tok in L.TOTAL or _has_native(tok, L.TOTAL_NATIVE):
        return "total"
    return None


def _near_negation(tokens: list[str], i: int) -> bool:
    return any(t in L.NEG for t in tokens[max(0, i - 2): i + 3])


def extract_amounts(tokens: list[str]) -> dict:
    """Work out which number is the agreed amount, the advance and the balance."""
    nums = find_numbers(tokens)
    out: dict = {}
    keywords: list[tuple[int, str]] = []
    for i, t in enumerate(tokens):
        role = _role(t)
        if not role:
            continue
        if role in ("advance", "pending") and _near_negation(tokens, i):
            out[role] = 0                    # "no advance", "advance illa"
            continue
        keywords.append((i, role))

    pairs = []
    for ki, (ti, role) in enumerate(keywords):
        max_d = 2 if role == "total" else 3
        for ni, num in enumerate(nums):
            if num.start > ti:
                d, after = num.start - ti, 0
            else:
                d, after = ti - (num.end - 1), 1
            if d <= max_d:
                pairs.append((d, after, ki, ni))
    pairs.sort()                              # nearest first, number-after-keyword wins ties
    used_k: set[int] = set()
    used_n: set[int] = set()
    for _, _, ki, ni in pairs:
        if ki in used_k or ni in used_n:
            continue
        used_k.add(ki)
        used_n.add(ni)
        role = keywords[ki][1]
        out.setdefault(role if role != "total" else "amount", nums[ni].value)

    if "amount" not in out:
        for ni, num in enumerate(nums):
            if ni in used_n or num.value <= 0 or _dateish(tokens, num):
                continue
            near_rupee = (num.end < len(tokens) and tokens[num.end] in L.RUPEE) or (
                num.start > 0 and tokens[num.start - 1] in L.RUPEE)
            if num.value >= 50 or near_rupee:
                out["amount"] = num.value
                break
    return out


# --- people and work -------------------------------------------------------

def _work_label(tok: str) -> str | None:
    for label, words in L.WORKS:
        for w in words:
            if w.isascii():
                if tok == w or (len(w) >= 5 and tok.startswith(w)):
                    return label
            elif w in tok:
                return label
    return None


def _is_generic_work(tok: str) -> bool:
    return any((tok == w or tok.startswith(w)) if w.isascii() else w in tok
               for w in L.GENERIC_WORK)


def _weekday_of(tok: str) -> int | None:
    if tok in L.DAYS:
        return L.DAYS[tok]
    for p, d in L.DAY_PREFIXES.items():
        if tok.startswith(p):
            return d
    for p, d in L.DAYS_NATIVE.items():
        if p in tok:
            return d
    return None


def _valid_name(tok: str) -> bool:
    if len(tok) < 2 or any(ch.isdigit() for ch in tok) or not any(ch.isalpha() for ch in tok):
        return False
    if tok in L.STOP or tok in L.RUPEE or tok in L.NEG or tok in L.NAME_POSTPOS:
        return False
    if tok in L.TA_HINTS or tok in L.HI_HINTS or tok in L.MONTHS or tok in L.TOMORROW:
        return False
    if _is_word_num(tok) or _role(tok) or _weekday_of(tok) is not None:
        return False
    if _work_label(tok) or _is_generic_work(tok):
        return False
    return True


def _pretty(tok: str) -> str:
    return tok[:1].upper() + tok[1:].lower() if tok.isascii() else tok


def extract_customer(text: str, raw: list[str], low: list[str]) -> str | None:
    for pat in (_PAT_POSS, _PAT_FOR):
        for m in pat.finditer(text):
            if _valid_name(m.group(1).lower()):
                return _pretty(m.group(1))
    for i in range(len(low) - 1):                    # "Ravi veetla", "Suresh ke ghar"
        if low[i + 1] in L.NAME_POSTPOS and _valid_name(low[i]):
            if i > 0 and _valid_name(low[i - 1]) and raw[i - 1][:1].isupper() and raw[i][:1].isupper():
                return f"{_pretty(raw[i - 1])} {_pretty(raw[i])}"
            return _pretty(raw[i])
    cands = [i for i, t in enumerate(low) if _valid_name(t)]
    for i in cands:                                    # a capitalised word, e.g. "Anita bike service"
        if raw[i][:1].isupper() and raw[i].isascii():
            return _pretty(raw[i])
    for i in cands:                                    # any unknown word (native script / lower case)
        return _pretty(raw[i])
    return None


def extract_work(raw: list[str], low: list[str], skip: set[str]) -> str | None:
    for t in low:
        label = _work_label(t)
        if label:
            return label
    for t in low:
        if _is_generic_work(t):
            return L.GENERIC_LABEL
    words = [raw[i] for i, t in enumerate(low)
             if t not in skip and len(t) >= 3 and _valid_name(t) and not _DIGIT.match(t)]
    return " ".join(_pretty(w) for w in words[:3]) or None


# --- dates -----------------------------------------------------------------

def _fmt_day(d: dt.date) -> str:
    return f"{d.day} {L.MONTH_ABBR[d.month]}"


def parse_deadline(text: str, today: dt.date | None = None) -> tuple[str | None, str | None]:
    """Return (label, ISO date) for phrases like 'Saturday', 'naalaikku', '5 Dec', '3 days'."""
    today = today or today_ist()
    raw, low = tokenize(text)
    joined = " ".join(low)

    if any(w in low for w in L.DAY_AFTER) or _has_native(text, L.DAY_AFTER_NATIVE) \
            or "day after tomorrow" in joined:
        d = today + dt.timedelta(days=2)
        return "Day after tomorrow", d.isoformat()
    if any(w in low for w in L.TOMORROW) or _has_native(text, L.TOMORROW_NATIVE):
        return "Tomorrow", (today + dt.timedelta(days=1)).isoformat()
    if any(w in low for w in L.TODAY) or _has_native(text, L.TODAY_NATIVE):
        return "Today", today.isoformat()

    weekday = next((w for w in (_weekday_of(t) for t in low) if w is not None), None)
    if weekday is not None:
        ahead = (weekday - today.weekday()) % 7 or 7
        d = today + dt.timedelta(days=ahead)
        return WEEKDAYS_EN[weekday], d.isoformat()

    for i, t in enumerate(low):                        # "5 Dec", "December 5", "5th of Dec"
        if t not in L.MONTHS:
            continue
        for j in (i - 1, i - 2, i + 1):
            if 0 <= j < len(low) and _DIGIT.match(low[j]) and 1 <= float(low[j]) <= 31:
                try:
                    d = dt.date(today.year, L.MONTHS[t], int(float(low[j])))
                    if d < today:
                        d = d.replace(year=today.year + 1)
                except ValueError:
                    continue
                return _fmt_day(d), d.isoformat()

    for num in find_numbers(low):                      # "3 days", "teen din", "2 weeks"
        unit = low[num.end] if num.end < len(low) else ""
        if unit in L.DAY_UNITS and 0 < num.value <= 120:
            d = today + dt.timedelta(days=num.value * L.DAY_UNITS[unit])
            return f"In {num.value * L.DAY_UNITS[unit]} days", d.isoformat()
    if any(w in low for w in L.NEXT_WORDS) and any(u in low for u in ("week", "hafte", "vaaram")):
        return "Next week", (today + dt.timedelta(days=7)).isoformat()
    return None, None


# --- whole utterances ------------------------------------------------------

def parse_utterance(text: str, today: dt.date | None = None) -> dict:
    """Extract whatever can be found; only keys that were found appear in the result."""
    raw, low = tokenize(text)
    found: dict = {}
    amounts = extract_amounts(low)
    found.update(amounts)

    customer = extract_customer(text, raw, low)
    if customer:
        found["customer"] = customer
    skip = {t.lower() for t in customer.split()} if customer else set()
    work = extract_work(raw, low, skip)
    if work:
        found["work"] = work

    label, iso = parse_deadline(text, today)
    if label:
        found["deadline_text"] = label
        found["deadline_date"] = iso
    return found


def is_negative(text: str) -> bool:
    _, low = tokenize(text)
    return any(t in L.NEG for t in low)


def parse_answer(field: str, text: str, today: dt.date | None = None) -> dict:
    """Interpret a short reply to a clarifying question about one field."""
    raw, low = tokenize(text)
    if not low:
        return {}
    if field == "customer":
        name = extract_customer(text, raw, low)
        if not name:
            words = [_pretty(r) for r, t in zip(raw, low) if _valid_name(t)]
            name = " ".join(words[:3]) or None
        return {"customer": name} if name else {}
    if field == "work":
        work = extract_work(raw, low, set())
        return {"work": work} if work else {}
    if field in ("amount", "advance"):
        if field == "advance" and is_negative(text):
            return {"advance": 0}
        nums = [n for n in find_numbers(low) if not _dateish(low, n)]
        return {field: nums[0].value} if nums else {}
    if field == "deadline":
        if is_negative(text):
            return {"deadline_text": "", "deadline_date": None}
        label, iso = parse_deadline(text, today)
        return {"deadline_text": label, "deadline_date": iso} if label else {}
    return {}
