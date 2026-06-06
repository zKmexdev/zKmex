import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.services.pricing import PricingEngine, TIERS
from app.services.proof import ProofEngine, WorkReceipt
from app.config import Config


def test_tiers_exist():
    assert set(TIERS.keys()) == {"consumer", "pro", "datacenter"}


def test_demand_multiplier_rises():
    p = PricingEngine(Config)
    assert p.demand_multiplier(0.0) == 1.0
    assert p.demand_multiplier(1.0) > p.demand_multiplier(0.0)


def test_higher_tier_costs_more():
    p = PricingEngine(Config)
    cons = p.usd_per_hr("consumer", 0.0)
    dc = p.usd_per_hr("datacenter", 0.0)
    assert dc > cons


def test_demand_increases_price():
    p = PricingEngine(Config)
    calm = p.usd_per_hr("pro", 0.0)
    busy = p.usd_per_hr("pro", 0.9)
    assert busy > calm


def test_sol_cost_uses_price():
    p = PricingEngine(Config)
    cost_150 = p.sol_cost("pro", 4, 0.0, 150.0)
    cost_300 = p.sol_cost("pro", 4, 0.0, 300.0)
    assert cost_150 > cost_300  # higher SOL price → fewer SOL needed


def test_unknown_tier():
    p = PricingEngine(Config)
    try:
        p.usd_per_hr("nope", 0.0)
        assert False
    except ValueError:
        pass


def test_receipt_verifies():
    pr = ProofEngine(Config)
    r = pr.issue("job1", "node1", "pro:4h", "digest")
    assert pr.verify(r) is True


def test_tampered_receipt_fails():
    pr = ProofEngine(Config)
    r = pr.issue("job1", "node1", "pro:4h", "digest")
    bad = WorkReceipt(r.job_id, r.node_id, "pro:8h", r.result_digest, r.nonce, r.receipt)
    assert pr.verify(bad) is False
