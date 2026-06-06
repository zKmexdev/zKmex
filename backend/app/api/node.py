from flask import Blueprint, jsonify, request
from app.services.registry import nodes
from app.utils.logger import get_logger

bp = Blueprint("node", __name__)
logger = get_logger(__name__)


@bp.post("/node/register")
def register():
    body = request.get_json(silent=True) or {}
    for f in ["operator", "gpu_tier"]:
        if not body.get(f):
            return jsonify({"error": f"Missing: {f}"}), 400
    try:
        node = nodes.register(body["operator"], body["gpu_tier"], int(body.get("count", 1)))
        return jsonify(node.to_dict()), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@bp.get("/nodes")
def list_nodes():
    tier = request.args.get("tier")
    ns = nodes.list_all(tier=tier)
    return jsonify({"nodes": [n.to_dict() for n in ns], "total": len(ns)})


@bp.get("/earnings/<operator>")
def earnings(operator: str):
    return jsonify(nodes.earnings_for(operator))
