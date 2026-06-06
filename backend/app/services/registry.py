"""Shared singletons so all blueprints operate on one network state."""
from app.services.solana_client import SolanaClient
from app.services.pricing import PricingEngine
from app.services.node_registry import NodeRegistry
from app.services.proof import ProofEngine
from app.services.job_engine import JobEngine
from app.services.mining import MiningEngine
from app.services.planner import PaymentAgent

solana = SolanaClient()
pricing = PricingEngine()
nodes = NodeRegistry()
proof = ProofEngine()
jobs = JobEngine(solana=solana, pricing=pricing, registry=nodes, proof=proof)
mining = MiningEngine(registry=nodes)
agent = PaymentAgent(engine=jobs)
