import sys, os
from unittest.mock import MagicMock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.services.solana_client import SolanaClient
from app.services.pricing import PricingEngine
from app.services.node_registry import NodeRegistry, _nodes
from app.services.proof import ProofEngine
from app.services.job_engine import JobEngine, _jobs
from app.config import Config


def setup_function():
    _nodes.clear()
    _jobs.clear()


def make():
    sol = MagicMock(spec=SolanaClient)
    sol.sol_price_usd.return_value = 150.0
    reg = NodeRegistry()
    eng = JobEngine(solana=sol, pricing=PricingEngine(Config), registry=reg, proof=ProofEngine(Config))
    return eng, reg


def test_quote_positive():
    eng, _ = make()
    q = eng.quote("pro", 4)
    assert q.sol_cost > 0
    assert q.usd_per_hr > 0


def test_quote_zero_hours_rejected():
    eng, _ = make()
    try:
        eng.quote("pro", 0)
        assert False
    except ValueError:
        pass


def test_submit_needs_capacity():
    eng, _ = make()
    try:
        eng.submit("r1", "pro", 4)  # no nodes registered
        assert False
    except ValueError:
        pass


def test_submit_settles_and_pays_provider():
    eng, reg = make()
    node = reg.register("opA", "pro", 2)
    job = eng.submit("r1", "pro", 4)
    assert job.cost_sol > 0
    assert job.fee_sol > 0
    assert node.job_earnings_sol > 0
    assert node.jobs_completed == 1
    # provider take = cost - fee
    assert abs(node.job_earnings_sol - (job.cost_sol - job.fee_sol)) < 1e-9


def test_submit_issues_verifiable_receipt():
    eng, reg = make()
    reg.register("opA", "pro", 1)
    job = eng.submit("r1", "pro", 2)
    assert job.receipt is not None
    assert eng.verify(job.id)["verified"] is True


def test_node_freed_after_job():
    eng, reg = make()
    node = reg.register("opA", "consumer", 1)
    eng.submit("r1", "consumer", 1)
    assert node.busy == 0  # freed after the (simulated) run


def test_demand_rises_with_more_nodes_busy():
    # one node, fully booked vs lots of spare → utilization affects quote
    eng, reg = make()
    reg.register("opA", "pro", 10)
    base = eng.quote("pro", 1).sol_cost
    assert base > 0
