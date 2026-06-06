from flask import Blueprint, jsonify, request
from app.services.registry import jobs, agent
from app.utils.logger import get_logger

bp = Blueprint("job", __name__)
logger = get_logger(__name__)


@bp.post("/quote")
def quote():
    body = request.get_json(silent=True) or {}
    tier = body.get("gpu_tier", "consumer")
    hours = body.get("gpu_hours")
    if hours is None:
        return jsonify({"error": "gpu_hours required"}), 400
    try:
        return jsonify(jobs.quote(tier, float(hours)).to_dict())
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@bp.post("/submit")
def submit():
    body = request.get_json(silent=True) or {}
    for f in ["renter", "gpu_tier", "gpu_hours"]:
        if f not in body:
            return jsonify({"error": f"Missing: {f}"}), 400
    try:
        job = jobs.submit(body["renter"], body["gpu_tier"], float(body["gpu_hours"]))
        return jsonify(job.to_dict()), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Submit error: {e}")
        return jsonify({"error": str(e)}), 500


@bp.post("/plan")
def plan():
    body = request.get_json(silent=True) or {}
    prompt = body.get("prompt", "").strip()
    if not prompt:
        return jsonify({"error": "prompt required"}), 400
    try:
        return jsonify(agent.plan(prompt))
    except Exception as e:
        logger.error(f"Plan error: {e}")
        return jsonify({"error": str(e)}), 500


@bp.get("/<job_id>/verify")
def verify(job_id: str):
    return jsonify(jobs.verify(job_id))


@bp.get("/list")
def list_jobs():
    renter = request.args.get("renter")
    items = jobs.list_jobs(renter=renter, limit=min(int(request.args.get("limit", 50)), 200))
    return jsonify({"jobs": [j.to_dict() for j in items], "total": len(items)})
