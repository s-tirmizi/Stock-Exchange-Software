from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200


def test_list_banks():
    r = client.get("/api/banks")
    assert r.status_code == 200
    assert len(r.json()) == 8


def test_bank_detail_hbl():
    r = client.get("/api/banks/HBL")
    assert r.status_code == 200
    body = r.json()
    assert body["symbol"] == "HBL"
    assert body["data_status"] == "DEMO"


def test_bank_detail_mebl_full_architecture():
    r = client.get("/api/banks/MEBL")
    body = r.json()
    assert body["quote"]["price"] is not None
    assert body["kpis"] is not None
    assert body["risk_score"] is not None


def test_ranking_route_not_shadowed_by_symbol_route():
    r = client.get("/api/banks/ranking")
    assert r.status_code == 200
    rows = r.json()
    assert len(rows) == 8
    assert rows[0]["rank"] == 1


def test_screener_filters():
    r = client.get("/api/banks/screener", params={"roe_min": 0.5})
    assert r.status_code == 200
    assert r.json() == []  # no demo bank has ROE > 50%


def test_compare_requires_2_to_8_symbols():
    r = client.get("/api/banks/compare", params={"symbols": "HBL"})
    assert r.status_code == 400


def test_compare_ok():
    r = client.get("/api/banks/compare", params={"symbols": "HBL,MEBL,UBL"})
    assert r.status_code == 200
    assert len(r.json()["rows"]) == 3


def test_ai_research_never_fabricates_when_no_llm_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    r = client.get("/api/banks/HBL/ai-research")
    body = r.json()
    assert "rule-based-fallback" in body["generator"]
    assert body["ai_generated"] is True


def test_invalid_symbol_returns_404():
    r = client.get("/api/banks/NOTABANK")
    assert r.status_code == 404
