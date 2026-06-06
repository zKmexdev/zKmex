"""
Pricing — GPU tiers and demand-based per-GPU-hour pricing.

Each tier has a base $/GPU-hr. The live price rises with the tier's utilization (demand) and is
quoted in SOL at the current SOL/USD price. Mining yield is a flat SOL/idle-GPU-hr.
"""
from dataclasses import dataclass
from typing import Optional

from app.config import Config
from app.utils.helpers import clamp, safe_div


@dataclass
class Tier:
    name: str
    gpu: str
    base_usd_per_hr: float


TIERS = {
    "consumer":   Tier("consumer", "RTX 4090", 0.40),
    "pro":        Tier("pro", "A100 80GB", 1.80),
    "datacenter": Tier("datacenter", "H100", 3.50),
}


class PricingEngine:
    def __init__(self, config: type = Config):
        self._slope = config.DEMAND_PRICE_SLOPE

    def tier(self, name: str) -> Tier:
        if name not in TIERS:
            raise ValueError(f"Unknown tier: {name}")
        return TIERS[name]

    def demand_multiplier(self, utilization: float) -> float:
        """1.0 at zero utilization, rising toward 1+slope as utilization → 1."""
        return 1.0 + self._slope * clamp(utilization, 0.0, 1.0)

    def usd_per_hr(self, tier_name: str, utilization: float) -> float:
        t = self.tier(tier_name)
        return t.base_usd_per_hr * self.demand_multiplier(utilization)

    def sol_cost(self, tier_name: str, gpu_hours: float, utilization: float,
                 sol_price_usd: float) -> float:
        usd = self.usd_per_hr(tier_name, utilization) * gpu_hours
        return safe_div(usd, sol_price_usd)

    def list_tiers(self) -> list[dict]:
        return [
            {"tier": t.name, "gpu": t.gpu, "base_usd_per_hr": t.base_usd_per_hr}
            for t in TIERS.values()
        ]
