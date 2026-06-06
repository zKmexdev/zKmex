"""
Job engine — quote, schedule, run, settle, and prove a compute job.

Scheduling: pick the registered node in the requested tier with the most available capacity.
Settlement: renter pays SOL (priced by tier + live demand); the provider is credited minus the
protocol fee; a verifiable work receipt is issued. Idle GPUs accrue mining yield separately.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from app.config import Config
from app.services.solana_client import SolanaClient
from app.services.pricing import PricingEngine
from app.services.node_registry import NodeRegistry, Node
from app.services.proof import ProofEngine, WorkReceipt
from app.utils.logger import get_logger
from app.utils.helpers import new_id, utcnow_iso, sha256_hex, short_id
from app.utils.rate_limiter import job_limiter

logger = get_logger(__name__)

_jobs: dict[str, "Job"] = {}


class JobStatus(str, Enum):
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Job:
    id: str
    renter: str
    gpu_tier: str
    gpu_hours: float
    node_id: str
    cost_sol: float
    fee_sol: float
    status: JobStatus = JobStatus.COMPLETED
    receipt: Optional[WorkReceipt] = None
    created_at: str = field(default_factory=utcnow_iso)

    def to_dict(self) -> dict:
        d = {
            "id": self.id, "renter": self.renter, "gpu_tier": self.gpu_tier,
            "gpu_hours": self.gpu_hours, "node_id": self.node_id,
            "cost_sol": round(self.cost_sol, 6), "fee_sol": round(self.fee_sol, 6),
            "status": self.status.value, "created_at": self.created_at,
        }
        if self.receipt:
            d["receipt"] = self.receipt.to_dict()
        return d


@dataclass
class JobQuote:
    gpu_tier: str
    gpu_hours: float
    utilization: float
    usd_per_hr: float
    sol_cost: float

    def to_dict(self) -> dict:
        return {
            "gpu_tier": self.gpu_tier, "gpu_hours": self.gpu_hours,
            "utilization": round(self.utilization, 4),
            "usd_per_hr": round(self.usd_per_hr, 4),
            "sol_cost": round(self.sol_cost, 6),
        }


class JobEngine:
    def __init__(self, solana: Optional[SolanaClient] = None,
                 pricing: Optional[PricingEngine] = None,
                 registry: Optional[NodeRegistry] = None,
                 proof: Optional[ProofEngine] = None,
                 config: type = Config):
        self._config = config
        self._sol = solana or SolanaClient(config)
        self._pricing = pricing or PricingEngine(config)
        self._registry = registry or NodeRegistry()
        self._proof = proof or ProofEngine(config)

    def quote(self, gpu_tier: str, gpu_hours: float) -> JobQuote:
        if gpu_hours <= 0:
            raise ValueError("gpu_hours must be positive")
        util = self._registry.tier_utilization(gpu_tier)
        usd_per_hr = self._pricing.usd_per_hr(gpu_tier, util)
        sol_cost = self._pricing.sol_cost(gpu_tier, gpu_hours, util, self._sol.sol_price_usd())
        return JobQuote(gpu_tier=gpu_tier, gpu_hours=gpu_hours, utilization=util,
                        usd_per_hr=usd_per_hr, sol_cost=sol_cost)

    def _pick_node(self, gpu_tier: str) -> Node:
        candidates = [n for n in self._registry.list_all(gpu_tier) if n.available > 0]
        if not candidates:
            raise ValueError(f"No available {gpu_tier} capacity")
        return max(candidates, key=lambda n: n.available)

    def submit(self, renter: str, gpu_tier: str, gpu_hours: float) -> Job:
        job_limiter.acquire()
        q = self.quote(gpu_tier, gpu_hours)
        node = self._pick_node(gpu_tier)

        # run the job (simulated): occupy one GPU, settle, free it
        node.busy += 1
        fee = q.sol_cost * self._config.PROTOCOL_FEE_BPS / 10_000
        provider_take = q.sol_cost - fee
        node.job_earnings_sol += provider_take
        node.jobs_completed += 1
        node.busy -= 1

        job_id = new_id()
        result_digest = sha256_hex(f"{job_id}:{gpu_tier}:{gpu_hours}:result")
        spec = f"{gpu_tier}:{gpu_hours}h"
        receipt = self._proof.issue(job_id, node.id, spec, result_digest)

        job = Job(id=job_id, renter=renter, gpu_tier=gpu_tier, gpu_hours=gpu_hours,
                  node_id=node.id, cost_sol=q.sol_cost, fee_sol=fee, receipt=receipt)
        _jobs[job.id] = job
        logger.info(f"Job {short_id(job.id)}: {gpu_hours}h {gpu_tier} on {short_id(node.id)} "
                    f"cost={q.sol_cost:.6f} SOL, receipt issued")
        return job

    def get(self, job_id: str) -> Optional[Job]:
        return _jobs.get(job_id)

    def verify(self, job_id: str) -> dict:
        job = _jobs.get(job_id)
        if not job or not job.receipt:
            return {"job_id": job_id, "verified": False, "error": "no receipt"}
        return {"job_id": job_id, "verified": self._proof.verify(job.receipt),
                "receipt": job.receipt.receipt}

    def list_jobs(self, renter: Optional[str] = None, limit: int = 50) -> list[Job]:
        jobs = list(reversed(list(_jobs.values())))
        if renter:
            jobs = [j for j in jobs if j.renter == renter]
        return jobs[:limit]
