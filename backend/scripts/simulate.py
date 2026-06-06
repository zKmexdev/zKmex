#!/usr/bin/env python3
"""Register nodes, run jobs (settling SOL + receipts), mine idle GPUs, verify a receipt."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from unittest.mock import MagicMock
from app.services.solana_client import SolanaClient
from app.services.pricing import PricingEngine
from app.services.node_registry import NodeRegistry
from app.services.proof import ProofEngine
from app.services.job_engine import JobEngine
from app.services.mining import MiningEngine


def main():
    print("\nzKmex Simulation\n" + "=" * 56)

    sol = MagicMock(spec=SolanaClient)
    sol.sol_price_usd.return_value = 150.0
    registry = NodeRegistry()
    engine = JobEngine(solana=sol, pricing=PricingEngine(), registry=registry, proof=ProofEngine())
    mining = MiningEngine(registry=registry)

    # providers register GPUs
    registry.register("opA", "consumer", 4)
    registry.register("opB", "pro", 2)
    registry.register("opC", "datacenter", 1)
    print("\nNetwork:")
    for n in registry.list_all():
        print(f"  {n.operator} · {n.count}x {n.gpu_tier}")

    # renters submit jobs
    print("\nJobs:")
    for renter, tier, hrs in [("r1", "consumer", 2), ("r2", "pro", 4), ("r3", "datacenter", 1)]:
        job = engine.submit(renter, tier, hrs)
        print(f"  {renter}: {hrs}h {tier} → cost {job.cost_sol:.6f} SOL "
              f"| receipt {job.receipt.receipt[:12]}… | verified={engine.verify(job.id)['verified']}")

    # idle GPUs mine
    print("\nMining (idle GPUs earn):")
    m = mining.accrue(1.0)
    print(f"  {m['idle_gpus']} idle GPUs mined {m['total_mined_sol']:.6f} SOL in 1h")

    # earnings
    print("\nProvider earnings:")
    for op in ("opA", "opB", "opC"):
        e = registry.earnings_for(op)
        print(f"  {op}: jobs {e['job_earnings_sol']:.6f} + mining {e['mining_earnings_sol']:.6f} "
              f"= {e['total_earnings_sol']:.6f} SOL")

    print("\n" + "=" * 56)
    print("Rent settles in SOL with a verifiable receipt; idle GPUs mine. That's zKmex.\n")


if __name__ == "__main__":
    main()
