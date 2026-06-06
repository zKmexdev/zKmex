from flask import Blueprint, jsonify
from app.services.registry import nodes, pricing, solana, mining
from app.services.pricing import TIERS
from app.config import Config

bp = Blueprint("market", __name__)


@bp.get("/market")
def market():
    sol_usd = solana.sol_price_usd()
    out = []
    for name in TIERS:
        util = nodes.tier_utilization(name)
        usd = pricing.usd_per_hr(name, util)
        out.append({
            "tier": name,
            "gpu": TIERS[name].gpu,
            "utilization": round(util, 4),
            "usd_per_hr": round(usd, 4),
            "sol_per_hr": round(usd / sol_usd, 6) if sol_usd else 0,
        })
    return jsonify({
        "sol_price_usd": sol_usd,
        "mining_yield_per_gpu_hr": Config.MINING_BASE_YIELD_PER_HR,
        "tiers": out,
    })


@bp.post("/mining/accrue")
def accrue():
    return jsonify(mining.accrue(1.0))
