from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
SAMPLE = "Ravi veetla wiring work 4500 rupees, advance 1500 kuduthutaru. Saturday work mudikkanum."


def parse(text="", draft=None, asking=None, lang="ta"):
    body = {"text": text, "lang_hint": lang, "asking": asking}
    if draft is not None:
        body["draft"] = draft
    r = client.post("/api/parse", json=body)
    assert r.status_code == 200, r.text
    return r.json()


def test_health_and_mode_without_keys():
    assert client.get("/health").json() == {"ok": True, "mode": "basic"}


def test_pages_are_served():
    assert "VoiceProof" in client.get("/").text
    assert client.get("/c/abcdef123456").status_code == 200
    assert client.get("/c/not-an-id").status_code == 404


def test_complete_sentence_is_ready_with_readback():
    r = parse(SAMPLE)
    assert r["ready"] and r["question"] is None
    assert r["draft"]["pending"] == 3000
    assert r["language"] == "ta"
    assert "4,500" in r["readback"] and "3,000" in r["readback"]


def test_asks_for_missing_fields_one_at_a_time_then_finishes():
    r = parse("wiring work")
    assert r["question"]["field"] == "customer" and not r["ready"]
    r = parse("Ravi", r["draft"], "customer")
    assert r["question"]["field"] == "amount"
    r = parse("four thousand five hundred", r["draft"], "amount")
    assert r["question"]["field"] == "advance"
    r = parse("illa", r["draft"], "advance")
    assert r["question"]["field"] == "deadline"
    r = parse("no", r["draft"], "deadline")
    assert r["ready"] and r["draft"]["pending"] == 4500


def test_unparseable_answers_are_counted_and_become_manual():
    r = parse("wiring work for Ravi")
    assert r["question"]["field"] == "amount" and r["question"]["manual"] is False
    for _ in range(2):
        r = parse("hmm not sure", r["draft"], "amount")
    assert r["question"]["field"] == "amount" and r["question"]["manual"] is True


def test_warnings():
    r = parse("wiring for Ravi 1000 rupees advance 3000 tomorrow")
    assert [w["code"] for w in r["warnings"]] == ["advance_gt_amount"]
    assert r["draft"]["pending"] == 0


def test_spoken_correction_overwrites_and_recomputes():
    r = parse(SAMPLE)
    r = parse("amount 5000", r["draft"], None)
    assert r["draft"]["amount"] == 5000 and r["draft"]["pending"] == 3500
    assert r["warnings"] == []


def test_full_worker_and_customer_flow():
    draft = parse(SAMPLE)["draft"]
    rec = client.post("/api/records", json={**draft, "worker_name": "Murugan", "transcript": SAMPLE}).json()
    assert rec["pending"] == 3000 and rec["status"] == "waiting"

    mine = client.post("/api/records/lookup", json={"ids": [rec["id"], "000000000000"]}).json()
    assert [m["id"] for m in mine] == [rec["id"]]

    ans = client.post("/api/ask", json={"text": "How much does Ravi owe me?", "ids": [rec["id"]]}).json()
    assert ans["intent"] == "owed" and "3,000" in ans["answer"]

    ans = client.post("/api/ask", json={"text": "Ravi paid 1000", "ids": [rec["id"]]}).json()
    assert ans["intent"] == "payment" and "2,000" in ans["answer"]

    ans = client.post("/api/ask", json={"text": "Ravi evlo baaki", "ids": [rec["id"]], "lang_hint": "ta"}).json()
    assert "2,000" in ans["answer"]

    pub = client.get(f"/api/public/{rec['id']}").json()
    assert pub["customer"] == "Ravi" and pub["pending"] == 2000 and "transcript" not in pub

    done = client.post(f"/api/public/{rec['id']}/respond", json={"action": "confirm"}).json()
    assert done["status"] == "confirmed"
    assert client.post(f"/api/public/{rec['id']}/respond", json={"action": "dispute"}).status_code == 409


def test_total_pending_and_unknown_customer():
    recs = client.post("/api/demo").json()
    ids = [r["id"] for r in recs]
    total = client.post("/api/ask", json={"text": "how much total pending", "ids": ids}).json()
    assert total["intent"] == "total" and "8,700" in total["answer"]
    nobody = client.post("/api/ask", json={"text": "how much does Zubair owe me", "ids": ids}).json()
    assert nobody["intent"] == "not_found" and "Ravi" in nobody["answer"]
    assert client.post("/api/ask", json={"text": "hello", "ids": []}).json()["intent"] == "empty"


def test_validation_rejects_bad_records():
    assert client.post("/api/records", json={"customer": "A", "work": "B", "amount": 0}).status_code == 422
    assert client.post("/api/public/000000000000/respond", json={"action": "confirm"}).status_code == 404
    assert client.get("/api/public/zzzz").status_code == 404
