"""
Node registry — providers register GPUs into the network. Tracks capacity, busy count,
utilization, and earnings (job revenue + mining yield).
"""
from dataclasses import dataclass, field
from typing import Optional

from app.config import Config
from app.services.pricing import TIERS
from app.utils.logger import get_logger
from app.utils.helpers import new_id, utcnow_iso, safe_div, short_id

logger = get_logger(__name__)

_nodes: dict[str, "Node"] = {}


@dataclass
class Node:
    id: str
    operator: str
    gpu_tier: str
    count: int                 # number of GPUs this node contributes
    busy: int = 0              # GPUs currently running jobs
    job_earnings_sol: float = 0.0
    mining_earnings_sol: float = 0.0
    jobs_completed: int = 0
    created_at: str = field(default_factory=utcnow_iso)

    @property
    def available(self) -> int:
        return max(0, self.count - self.busy)

    @property
    def utilization(self) -> float:
        return safe_div(self.busy, self.count)

    @property
    def total_earnings_sol(self) -> float:
        return self.job_earnings_sol + self.mining_earnings_sol

    def to_dict(self) -> dict:
        return {
            "id": self.id, "operator": self.operator, "gpu_tier": self.gpu_tier,
            "gpu": TIERS[self.gpu_tier].gpu if self.gpu_tier in TIERS else self.gpu_tier,
            "count": self.count, "busy": self.busy, "available": self.available,
            "utilization": round(self.utilization, 4),
            "job_earnings_sol": round(self.job_earnings_sol, 6),
            "mining_earnings_sol": round(self.mining_earnings_sol, 6),
            "total_earnings_sol": round(self.total_earnings_sol, 6),
            "jobs_completed": self.jobs_completed,
            "created_at": self.created_at,
        }


class NodeRegistry:
    def register(self, operator: str, gpu_tier: str, count: int = 1) -> Node:
        if gpu_tier not in TIERS:
            raise ValueError(f"Unknown tier: {gpu_tier}")
        if count < 1:
            raise ValueError("count must be >= 1")
        node = Node(id=new_id(), operator=operator, gpu_tier=gpu_tier, count=count)
        _nodes[node.id] = node
        logger.info(f"Node registered: {short_id(node.id)} {operator[:8]} {count}x {gpu_tier}")
        return node

    def get(self, node_id: str) -> Optional[Node]:
        return _nodes.get(node_id)

    def list_all(self, tier: Optional[str] = None) -> list[Node]:
        nodes = list(_nodes.values())
        return [n for n in nodes if n.gpu_tier == tier] if tier else nodes

    def tier_utilization(self, tier: str) -> float:
        nodes = self.list_all(tier)
        total = sum(n.count for n in nodes)
        busy = sum(n.busy for n in nodes)
        return safe_div(busy, total)

    def earnings_for(self, operator: str) -> dict:
        nodes = [n for n in _nodes.values() if n.operator == operator]
        return {
            "operator": operator,
            "nodes": len(nodes),
            "job_earnings_sol": round(sum(n.job_earnings_sol for n in nodes), 6),
            "mining_earnings_sol": round(sum(n.mining_earnings_sol for n in nodes), 6),
            "total_earnings_sol": round(sum(n.total_earnings_sol for n in nodes), 6),
            "jobs_completed": sum(n.jobs_completed for n in nodes),
        }
