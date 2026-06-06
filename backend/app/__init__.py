import logging, warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from flask import Flask, jsonify
from flask_cors import CORS
from app.config import Config
from app.utils.logger import get_logger

logger = get_logger(__name__)


def create_app(config_class: type = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.json.ensure_ascii = False
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    logging.getLogger("werkzeug").setLevel(logging.WARNING)

    from app.api.node import bp as node_bp
    from app.api.job import bp as job_bp
    from app.api.market import bp as market_bp

    app.register_blueprint(node_bp, url_prefix="/api")
    app.register_blueprint(job_bp, url_prefix="/api/job")
    app.register_blueprint(market_bp, url_prefix="/api")

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "service": "zkmex"})

    logger.info("zKmex compute market initialized")
    return app
