"""
Mining — idle GPUs earn a base SOL yield so capacity is never truly idle.
Crediting `hours` of mining pays each node's *available* (non-busy) GPUs the base yield.
"""
from typing import Optional

from app.config import Config
from app.services.node_registry import NodeRegistry
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MiningEngine:
    def __init__(self, registry: Optional[NodeRegistry] = None, config: type = Config):
        self._registry = registry or NodeRegistry()
        self._base_yield = config.MINING_BASE_YIELD_PER_HR

    def accrue(self, hours: float = 1.0) -> dict:
        """Credit mining yield to every idle GPU across the network for `hours`."""
        total = 0.0
        idle_gpus = 0
        for node in self._registry.list_all():
            idle = node.available
            if idle <= 0:
                continue
            earned = idle * self._base_yield * hours
            node.mining_earnings_sol += earned
            total += earned
            idle_gpus += idle
        logger.info(f"Mining accrued: {total:.6f} SOL across {idle_gpus} idle GPUs over {hours}h")
        return {"hours": hours, "idle_gpus": idle_gpus, "total_mined_sol": round(total, 6),
                "yield_per_gpu_hr": self._base_yield}
