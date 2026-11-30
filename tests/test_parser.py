import datetime as dt

import pytest

from app import i18n, llm, parser

TODAY = dt.date(2026, 11, 28)  # a Saturday


def parse(text):
    return parser.parse_utterance(text, TODAY)


def test_tamil_english_mix():
    r = parse("Ravi veetla wiring work 4500 rupees, advance 1500 kuduthutaru. Saturday work mudikkanum.")
    assert r["customer"] == "Ravi"
    assert r["work"] == "Electrical wiring"
    assert (r["amount"], r["advance"]) == (4500, 1500)
    assert r["deadline_date"] == "2026-12-05"       # "Saturday" said on a Saturday means next week


def test_hindi_number_words_and_half():
    r = parse("Suresh ke ghar paint ka kaam, saadhe chaar hazaar rupaye, do hazaar advance diya, Monday tak khatam karna hai.")
    assert (r["customer"], r["work"]) == ("Suresh", "Painting")
    assert (r["amount"], r["advance"]) == (4500, 2000)
    assert r["deadline_date"] == "2026-11-30"


def test_english_words_possessive_and_no_advance():
    r = parse("Plumbing work at Anita's house, three thousand two hundred rupees, no advance, finish by tomorrow.")
    assert (r["customer"], r["work"], r["amount"], r["advance"]) == ("Anita", "Plumbing", 3200, 0)
    assert r["deadline_date"] == "2026-11-29"


def test_tamil_number_words():
    r = parse("Murugan veetu AC service, naalu aayiram anju nooru rupees, aayiram advance")
    assert (r["customer"], r["amount"], r["advance"]) == ("Murugan", 4500, 1000)
    assert r["work"] == "AC / appliance repair"


def test_tamil_script():
    r = parse("ரவி வீட்ல வயரிங் வேலை 4500 ரூபாய் அட்வான்ஸ் 1500 கொடுத்தாங்க சனிக்கிழமை முடிக்கணும்")
    assert (r["customer"], r["work"], r["amount"], r["advance"]) == ("ரவி", "Electrical wiring", 4500, 1500)
    assert r["deadline_text"] == "Saturday"


def test_devanagari_and_rupee_sign():
    r = parse("सुरेश के घर पेंट का काम ₹4,500 एडवांस 2000 सोमवार तक")
    assert (r["customer"], r["work"], r["amount"], r["advance"]) == ("सुरेश", "Painting", 4500, 2000)


def test_balance_instead_of_advance():
    r = parse("Lakshmi bike service 1200 balance 700 5th Dec")
    assert (r["amount"], r["pending"]) == (1200, 700)
    assert r["deadline_date"] == "2026-12-05"       # the 5 is a date, not an amount


@pytest.mark.parametrize("text,expected", [
    ("wiring 4500 advance illa", 0),
    ("wiring 4500 advance nahi", 0),
    ("wiring 4500 without advance", 0),
])
def test_advance_negation_never_steals_the_total(text, expected):
    r = parse(text)
    assert r["amount"] == 4500 and r["advance"] == expected


def test_k_suffix_and_relative_days():
    r = parse("Karthik fan repair 4.5k, 1.5k advance, in 3 days")
    assert (r["amount"], r["advance"]) == (4500, 1500)
    assert r["deadline_date"] == "2026-12-01"


def test_fractions_dedh_and_dhai():
    assert parse("dedh hazaar rupaye")["amount"] == 1500
    assert parse("dhai sau rupaye")["amount"] == 250


def test_phone_numbers_are_not_money():
    assert "amount" not in parse("call me on 9876543210")


def test_missing_fields_stay_missing():
    assert parse("wiring work") == {"work": "Electrical wiring"}


def test_answers_to_clarifying_questions():
    assert parser.parse_answer("advance", "illa", TODAY) == {"advance": 0}
    assert parser.parse_answer("advance", "ஆயிரம்", TODAY) == {"advance": 1000}
    assert parser.parse_answer("amount", "five thousand", TODAY) == {"amount": 5000}
    assert parser.parse_answer("deadline", "next monday", TODAY)["deadline_date"] == "2026-11-30"
    assert parser.parse_answer("deadline", "no", TODAY)["deadline_text"] == ""
    assert parser.parse_answer("customer", "Raman", TODAY) == {"customer": "Raman"}
    assert parser.parse_answer("work", "tile work", TODAY) == {"work": "Masonry / construction"}


@pytest.mark.parametrize("text,lang", [
    ("Ravi veetla wiring 4500 kuduthutaru", "ta"),
    ("Suresh ke ghar kaam hazaar diya", "hi"),
    ("plumbing work at the house for three thousand rupees", "en"),
    ("ரவி", "ta"),
    ("सुरेश", "hi"),
])
def test_language_detection(text, lang):
    assert parser.detect_language(text) == lang


def test_indian_digit_grouping():
    assert [i18n.inr(n) for n in (999, 4500, 150000, 12345678)] == ["999", "4,500", "1,50,000", "1,23,45,678"]


def test_llm_output_is_sanitised():
    out = llm.coerce('Sure! {"customer": " Ravi ", "amount": 4500.4, "advance": "lots", "language": "xx", "pending": -5}')
    assert out == {"customer": "Ravi", "amount": 4500}
    assert llm.coerce("no json here") is None
