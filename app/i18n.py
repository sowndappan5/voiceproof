"""Spoken and written replies in English, Tamil and Hindi.

The Tamil and Hindi strings are first drafts. Have a native speaker review them
before real users hear them.
"""
from __future__ import annotations

import datetime as dt
import re

from . import lexicon as L

LANGS = ("en", "ta", "hi")

WEEKDAYS = {
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    "ta": ["திங்கள்கிழமை", "செவ்வாய்க்கிழமை", "புதன்கிழமை", "வியாழக்கிழமை",
           "வெள்ளிக்கிழமை", "சனிக்கிழமை", "ஞாயிற்றுக்கிழமை"],
    "hi": ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"],
}

QUESTIONS = {
    "customer": {"en": "Who is the customer?",
                 "ta": "வாடிக்கையாளர் பெயர் என்ன?",
                 "hi": "ग्राहक का नाम क्या है?"},
    "work": {"en": "What work is it?", "ta": "என்ன வேலை?", "hi": "कौन सा काम है?"},
    "amount": {"en": "What is the agreed amount?",
               "ta": "ஒப்புக்கொண்ட தொகை எவ்வளவு?",
               "hi": "तय रकम कितनी है?"},
    "advance": {"en": "Was any advance paid?",
                "ta": "முன்பணம் ஏதாவது கொடுத்தார்களா?",
                "hi": "कुछ एडवांस दिया गया?"},
    "deadline": {"en": "By when should it be finished?",
                 "ta": "எப்போது முடிக்க வேண்டும்?",
                 "hi": "कब तक पूरा करना है?"},
}

READBACK = {
    "en": {"agreed": "Agreed amount {amount} rupees.", "advance": "Advance {advance}.",
           "noadv": "No advance.", "pending": "Pending {pending}.",
           "deadline": "Deadline {deadline}.", "confirm": "Is this correct?"},
    "ta": {"agreed": "ஒப்புக்கொண்ட தொகை {amount} ரூபாய்.", "advance": "முன்பணம் {advance}.",
           "noadv": "முன்பணம் இல்லை.", "pending": "நிலுவை {pending}.",
           "deadline": "கடைசி நாள் {deadline}.", "confirm": "இது சரியா?"},
    "hi": {"agreed": "तय रकम {amount} रुपये।", "advance": "एडवांस {advance}।",
           "noadv": "कोई एडवांस नहीं।", "pending": "बाकी {pending}।",
           "deadline": "आख़िरी तारीख़ {deadline}।", "confirm": "क्या यह सही है?"},
}

WARNINGS = {
    "advance_gt_amount": {"en": "Advance is more than the agreed amount. Please check.",
                          "ta": "முன்பணம் ஒப்புக்கொண்ட தொகையை விட அதிகம். சரிபார்க்கவும்.",
                          "hi": "एडवांस तय रकम से ज़्यादा है। कृपया जाँचिए।"},
    "amount_small": {"en": "The amount looks very small. Please check.",
                     "ta": "தொகை மிகக் குறைவாக உள்ளது. சரிபார்க்கவும்.",
                     "hi": "रकम बहुत कम लग रही है। जाँचिए।"},
    "amount_large": {"en": "That is a very large amount. Please check.",
                     "ta": "மிகப் பெரிய தொகை. சரிபார்க்கவும்.",
                     "hi": "बहुत बड़ी रकम है। जाँचिए।"},
    "mismatch": {"en": "Amount, advance and pending do not add up. Pending was recalculated.",
                 "ta": "தொகை, முன்பணம், நிலுவை பொருந்தவில்லை. நிலுவை மீண்டும் கணக்கிடப்பட்டது.",
                 "hi": "रकम, एडवांस और बाकी का हिसाब नहीं मिला। बाकी दोबारा निकाला गया।"},
}

ASK = {
    "owed_one": {"en": "{name} owes you {amount} rupees for {work}.",
                 "ta": "{name} உங்களுக்கு {work} வேலைக்கு {amount} ரூபாய் தர வேண்டும்.",
                 "hi": "{name} को आपको {work} के लिए {amount} रुपये देने हैं।"},
    "owed_many": {"en": "{name} owes you {amount} rupees across {n} jobs.",
                  "ta": "{name} உங்களுக்கு {n} வேலைகளுக்கு {amount} ரூபாய் தர வேண்டும்.",
                  "hi": "{name} को आपको {n} कामों के लिए {amount} रुपये देने हैं।"},
    "settled": {"en": "{name} has paid everything.",
                "ta": "{name} முழுவதையும் செலுத்திவிட்டார்.",
                "hi": "{name} ने सब चुका दिया है।"},
    "total": {"en": "Total pending is {amount} rupees. {list}",
              "ta": "மொத்த நிலுவை {amount} ரூபாய். {list}",
              "hi": "कुल बाकी {amount} रुपये है। {list}"},
    "none_pending": {"en": "Nothing is pending. All jobs are paid.",
                     "ta": "நிலுவை எதுவும் இல்லை.", "hi": "कुछ भी बाकी नहीं है।"},
    "no_records": {"en": "There are no jobs saved yet.",
                   "ta": "இன்னும் எந்த வேலையும் சேமிக்கப்படவில்லை.",
                   "hi": "अभी कोई काम सेव नहीं है।"},
    "paid_note": {"en": "Noted: {name} paid {paid} rupees. Pending now {amount} rupees.",
                  "ta": "பதிவு செய்யப்பட்டது: {name} {paid} ரூபாய் கொடுத்தார். இப்போது நிலுவை {amount} ரூபாய்.",
                  "hi": "दर्ज किया: {name} ने {paid} रुपये दिए। अब बाकी {amount} रुपये है।"},
    "paid_full": {"en": "Noted: {name} paid {paid} rupees. Fully paid now.",
                  "ta": "பதிவு செய்யப்பட்டது: {name} {paid} ரூபாய் கொடுத்தார். இப்போது முழுவதும் செலுத்தப்பட்டது.",
                  "hi": "दर्ज किया: {name} ने {paid} रुपये दिए। अब पूरा चुकता है।"},
    "not_found": {"en": "I could not find that customer. You have: {names}.",
                  "ta": "அந்த வாடிக்கையாளரைக் கண்டுபிடிக்க முடியவில்லை. உங்களிடம் உள்ளவர்கள்: {names}.",
                  "hi": "वह ग्राहक नहीं मिला। आपके पास हैं: {names}।"},
}


def inr(n: int) -> str:
    """Indian digit grouping: 150000 -> 1,50,000."""
    s = str(int(n))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    return re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head) + "," + tail


def pick(table: dict, lang: str) -> str:
    return table.get(lang) or table["en"]


def question(field: str, lang: str) -> str:
    return pick(QUESTIONS[field], lang)


def warning(code: str, lang: str) -> str:
    return pick(WARNINGS[code], lang)


def deadline_display(date_iso: str | None, text: str | None, lang: str) -> str:
    if date_iso:
        d = dt.date.fromisoformat(date_iso)
        return f"{WEEKDAYS[lang][d.weekday()]}, {d.day} {L.MONTH_ABBR[d.month]}"
    return text or ""


def readback(d, lang: str) -> str:
    r = READBACK.get(lang, READBACK["en"])
    parts = [f"{d.customer}, {d.work}.", r["agreed"].format(amount=inr(d.amount or 0))]
    parts.append(r["advance"].format(advance=inr(d.advance)) if d.advance else r["noadv"])
    parts.append(r["pending"].format(pending=inr(d.pending or 0)))
    dl = deadline_display(d.deadline_date, d.deadline_text, lang)
    if dl:
        parts.append(r["deadline"].format(deadline=dl))
    parts.append(r["confirm"])
    return " ".join(parts)
