import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.services.node_registry import NodeRegistry, _nodes
from app.services.mining import MiningEngine
from app.config import Config


def setup_function():
    _nodes.clear()


def test_register_node():
    reg = NodeRegistry()
    n = reg.register("opA", "pro", 3)
    assert n.count == 3
    assert n.available == 3
    assert n.utilization == 0.0


def test_register_unknown_tier():
    reg = NodeRegistry()
    try:
        reg.register("opA", "nope", 1)
        assert False
    except ValueError:
        pass


def test_tier_utilization():
    reg = NodeRegistry()
    n = reg.register("opA", "pro", 4)
    n.busy = 2
    assert abs(reg.tier_utilization("pro") - 0.5) < 1e-9


def test_mining_credits_idle_gpus():
    reg = NodeRegistry()
    reg.register("opA", "consumer", 4)
    reg.register("opB", "pro", 2)
    m = MiningEngine(registry=reg, config=Config)
    result = m.accrue(1.0)
    assert result["idle_gpus"] == 6
    assert result["total_mined_sol"] > 0


def test_mining_skips_busy_gpus():
    reg = NodeRegistry()
    n = reg.register("opA", "consumer", 4)
    n.busy = 4  # all busy
    m = MiningEngine(registry=reg, config=Config)
    result = m.accrue(1.0)
    assert result["idle_gpus"] == 0
    assert result["total_mined_sol"] == 0.0


def test_earnings_aggregates():
    reg = NodeRegistry()
    reg.register("opA", "pro", 1)
    reg.register("opA", "consumer", 2)
    e = reg.earnings_for("opA")
    assert e["nodes"] == 2
