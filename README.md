<div align="center">

# zKmex ⚡

**A permissionless GPU compute & mining protocol on Solana — rent GPUs, run AI jobs, and mine idle capacity, all settled in SOL with verifiable work receipts.**

*Idle GPUs earn. Hungry jobs run. Solana settles it, and a proof says it happened.*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)
[![CI](https://github.com/zKmex/zKmex/actions/workflows/ci.yml/badge.svg)](https://github.com/zKmex/zKmex/actions)
[![Solana](https://img.shields.io/badge/Solana-mainnet-9945FF.svg)](https://solana.com/)

[Quickstart](#quickstart) · [How it works](#how-it-works) · [Proofs](#verifiable-work-receipts) · [API](#api-reference)

</div>

---

## What zKmex is

The world is short on GPUs and full of idle ones. Gamers' 4090s sit dark at night; small farms have
spare A100 hours; nobody has a frictionless way to rent that capacity or pay for it without a
contract, a cloud account, and a wait.

zKmex is the market in the middle.

Providers register their GPUs into the network. Renters submit compute jobs — an inference run, a
fine-tune, a batch — and pay for them **in SOL**, priced per GPU-hour by tier and live demand. The
scheduler matches each job to the best available node. When a job finishes, the provider is paid in
the same transaction and the renter gets a **verifiable work receipt** — a cryptographic commitment
that the job ran with the parameters claimed. GPUs with no job to run **mine** idle capacity for a
base yield, so hardware never sits truly idle.

A built-in payment agent turns a plain-language request ("fine-tune a 7B model for ~4 hours") into a
concrete resource spec and a SOL cost estimate before you commit. Permissionless on both sides: any
wallet can rent, any wallet can provide.

---

## How it works

```
   renter                                         provider
     │  /submit "train X, 4h, A100"                 │  register GPU(s)
     ▼                                              ▼
 ┌────────────────┐      ┌──────────────┐    ┌──────────────────┐
 │ Payment Agent   │     │   Pricing     │    │   Node Registry   │
 │ NL → spec+quote │────▶│  $/GPU-hr by  │    │  specs · uptime · │
 └────────────────┘     │  tier+demand  │    │  earnings         │
                        └──────┬───────┘    └─────────┬────────┘
                               │                      │
                        ┌──────▼──────────────────────▼──────┐
                        │            Scheduler                 │
                        │  match job → best available node     │
                        └──────────────┬──────────────────────┘
                                       │  run, settle in SOL
                        ┌──────────────▼──────────────────────┐
                        │   Job Engine  →  Work Receipt (proof) │
                        │   provider paid, renter gets a proof   │
                        └──────────────────────────────────────┘
        idle nodes with no job  ──▶  Mining (base yield, never idle)
```

---

## GPU tiers & pricing

| Tier | Example | Base $/GPU-hr | Good for |
|------|---------|---------------|----------|
| `consumer` | RTX 4090 | $0.40 | inference, small fine-tunes |
| `pro` | A100 80GB | $1.80 | training, large batches |
| `datacenter` | H100 | $3.50 | frontier training, low-latency serve |

Prices are quoted in **SOL** at execution and float with **demand**: as a tier's utilization rises,
its price rises (and providers earn more); as it falls, jobs get cheaper. Idle nodes earn a base
**mining** yield so capacity is always doing something.

---

## Verifiable work receipts

Every completed job emits a **work receipt** — a hash commitment over the job spec, the assigned
node, the result digest, and a nonce:

```
receipt = H(job_id ‖ node_id ‖ spec ‖ result_digest ‖ nonce)
```

The renter can verify the receipt against the job they submitted, and the provider can't claim
payment for work that doesn't match. It's a lightweight, verifiable settlement layer today, designed
to drop into real zero-knowledge proof-of-compute as that tooling matures — hence the **zK**.

```json
{
  "job_id": "a91f…",
  "node_id": "node-07",
  "gpu_tier": "pro",
  "gpu_hours": 4.0,
  "cost_sol": 0.42,
  "result_digest": "9c1e…",
  "receipt": "4b7a…",
  "verified": true
}
```

---

## Quickstart

### Docker

```bash
git clone https://github.com/zKmex/zKmex.git
cd zKmex
cp .env.example .env
docker compose up
```

Dashboard: http://localhost:3000 · API: http://localhost:5001

### Manual

```bash
cd backend && pip install -e . && python run.py
cd frontend && npm install && npm run dev
```

---

## Configuration

```env
LLM_API_KEY=your_key
LLM_MODEL_NAME=claude-sonnet-4-6
SOLANA_RPC_URL=https://api.mainnet-beta.solana.com

PROTOCOL_FEE_BPS=100
MINING_BASE_YIELD_PER_HR=0.0002   # SOL per idle GPU-hour
DEMAND_PRICE_SLOPE=0.6
```

---

## API reference

| Method | Endpoint | Body / Params | Returns |
|--------|----------|---------------|---------|
| `POST` | `/api/node/register` | `{operator, gpu_tier, count}` | registered node |
| `GET`  | `/api/nodes` | `?tier=` | the network's nodes + utilization |
| `POST` | `/api/job/quote` | `{gpu_tier, gpu_hours}` | SOL cost at current demand |
| `POST` | `/api/job/submit` | `{renter, gpu_tier, gpu_hours}` | scheduled + settled job + receipt |
| `POST` | `/api/job/plan` | `{prompt}` | payment-agent spec + cost estimate |
| `GET`  | `/api/job/<id>/verify` | — | verify the job's work receipt |
| `GET`  | `/api/earnings/<operator>` | — | provider earnings (jobs + mining) |
| `GET`  | `/api/market` | — | per-tier price, utilization, mining yield |

---

## Project structure

```
zkmex/
├── backend/
│   ├── app/
│   │   ├── api/        # node, job, earnings, market endpoints
│   │   ├── models/     # Node, Job, WorkReceipt
│   │   ├── services/   # node registry, pricing, scheduler, job engine, mining, proof, agent
│   │   └── utils/      # logger, cache, rate limiter, retry, helpers
│   └── scripts/        # simulate: register nodes, run jobs, mine idle, verify receipts
├── frontend/           # Vue dashboard: market, rent, provide, jobs
└── tests/
```

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).

---

<div align="center">
<sub>Built on Solana. Rent GPUs, run jobs, mine idle capacity — settled in SOL, proven on receipt.</sub>
</div>
