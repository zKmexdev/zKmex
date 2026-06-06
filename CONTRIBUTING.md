# Contributing to zKmex

PRs welcome.

## Setup
```bash
git clone https://github.com/zKmex/zKmex.git
cd zKmex && cp .env.example .env
npm run setup
```

## Tests
```bash
pytest tests/ -v
```
Fully unit-tested with no API keys (SOL price mocked). Pricing, proofs, the job engine, nodes, and
mining are covered.

## Branches
`feature/`, `hotfix/`, `chore/`

## Commits
Conventional: `feat:`, `fix:`, `chore:`, `docs:`

## Roadmap
- Real GPU agent/daemon for providers (job pickup, sandboxed execution, heartbeat)
- On-chain SOL settlement + escrow program (Anchor)
- Real zero-knowledge proof-of-compute to replace hash receipts
- Live utilization-based price oracle
- Reputation/uptime scoring for providers
- Spot vs reserved capacity markets
