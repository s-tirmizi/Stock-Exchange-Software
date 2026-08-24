from app.banking.bank_risk import compute_bank_risk, overall_risk_score
from app.banking.bank_scoring import ScoreComponents, compute_overall_score
from app.banking.bank_valuation import compute_valuation, peer_median, percentile_rank
from app.banking.banking_kpis import compute_banking_kpis
from app.providers.demo import DemoProvider


def test_banking_kpis_from_demo_fundamentals():
    p = DemoProvider()
    f = p.get_fundamentals("HBL")
    kpis = compute_banking_kpis(f)
    assert 0 < kpis.casa_ratio < 1
    assert 0 < kpis.npl_ratio < 1
    assert kpis.roe is not None


def test_kpis_none_safe_on_missing_data():
    class Empty:
        net_interest_income = None
        total_assets = None
        casa_deposits = None
        total_deposits = None
        total_deposits_prior = None
        total_advances = None
        total_advances_prior = None
        npls = None
        npl_provisions = None
        operating_expenses = None
        total_income = None
        profit_after_tax = None
        total_equity = None
        liquid_assets = None
        capital_adequacy_ratio = None

    kpis = compute_banking_kpis(Empty())
    assert kpis.nim is None
    assert kpis.roe is None
    assert kpis.npl_ratio is None


def test_valuation_and_peer_percentile():
    vals = [10.0, 12.0, 8.0, 15.0]
    med = peer_median(vals)
    assert med == 11.0
    pct = percentile_rank(8.0, vals, lower_is_better=True)
    # value itself is included in the peer set, so the best possible score
    # for the single lowest value among n peers is (n-1)/n * 100.
    assert pct == 75.0


def test_overall_score_weighted_average_skips_missing():
    comps = ScoreComponents(technical=80, fundamental=70, risk=60)
    result = compute_overall_score(comps)
    assert result.overall is not None
    assert result.label in {"Strong Research Profile", "Positive Research Profile", "Neutral Research Profile", "Weak Research Profile"}


def test_overall_score_none_when_all_missing():
    result = compute_overall_score(ScoreComponents())
    assert result.overall is None
    assert result.label == "Insufficient Data"


def test_risk_factors_never_fabricate_missing_metric():
    from app.banking.banking_kpis import BankingKPIs
    empty_kpis = BankingKPIs(None, None, None, None, None, None, None, None, None, None, None, None)
    factors = compute_bank_risk(empty_kpis, None, None, source="test", as_of=None)
    assert all(f.score is None for f in factors)
    assert all(f.explanation == "Data unavailable." for f in factors)
    assert overall_risk_score(factors) is None
