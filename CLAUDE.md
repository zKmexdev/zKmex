# zKmex

## Overview
A permissionless **GPU compute & mining protocol on Solana**. Providers register GPUs; renters run
AI jobs paid in **SOL**, priced per GPU-hour by tier and live demand; idle GPUs **mine** a base
yield; every completed job emits a **verifiable work receipt**. A payment agent turns a plain-language
request into a job spec + SOL quote.

## Stack
- **Backend**: Python 3.11, Flask 3.0, httpx
- **Frontend**: Vue 3 + Vite
- **AI**: Anthropic Claude (primary), DeepInfra (fallback)

## Structure
```
backend/app/services/
  pricing.py        — GPU tiers + demand-based $/GPU-hr, SOL conversion [core]
  node_registry.py  — providers/GPUs, capacity, utilization, earnings
  scheduler         — (in job_engine) pick node with most available capacity
  job_engine.py     — quote → schedule → settle SOL → issue receipt [core]
  proof.py          — verifiable work receipts: H(job‖node‖spec‖digest‖nonce‖salt) [core]
  mining.py         — idle GPUs accrue base SOL yield
  planner.py        — payment agent: NL request → spec + SOL quote (LLM)
  solana_client.py  — SOL/USD price
  registry.py       — shared singletons
```

## Pricing
tier base $/hr × demand multiplier (1 + slope × utilization), converted to SOL at live price.
consumer (RTX 4090 $0.40) · pro (A100 $1.80) · datacenter (H100 $3.50).

## Work receipts (the "zK")
`receipt = sha256(job_id ‖ node_id ‖ spec ‖ result_digest ‖ nonce ‖ salt)`. Renter verifies;
provider can't claim payment for mismatched work. Lightweight today, designed to drop into real
zero-knowledge proof-of-compute later.

## API
- `POST /api/node/register` · `GET /api/nodes` · `GET /api/earnings/<operator>`
- `POST /api/job/quote` · `POST /api/job/submit` · `POST /api/job/plan` · `GET /api/job/<id>/verify`
- `GET  /api/market` · `POST /api/mining/accrue`

## Dev
```bash
npm run dev      # both servers
pytest tests/ -v # no API keys needed (SOL price mocked)
python backend/scripts/simulate.py  # register nodes, run jobs, mine, verify receipts
```
Tests cover pricing (tier/demand/SOL), proofs (verify + tamper), the job engine (settle, pay
provider, receipt), and nodes/mining (utilization, idle-GPU yield).

## Note on git
Commits authored anonymously as the project (no personal contributor).
