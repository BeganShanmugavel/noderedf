import logging

from flask import Flask
from flask_cors import CORS

from .config import Config
from .extensions import db
from .routes.api import api
from .services.simulator import simulator
from .services.user_service import ensure_default_accounts


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    logging.basicConfig(level=logging.INFO)

    db.init_app(app)
    CORS(app)
    app.register_blueprint(api)

    with app.app_context():
        db.create_all()
        ensure_default_accounts()

    simulator.interval_sec = app.config["SIMULATOR_INTERVAL_SEC"]
    simulator.batch_size = app.config["SIMULATOR_BATCH_SIZE"]
    simulator.start(app)

    @app.get("/health")
    def health():
        return {
            "status": "ok",
            "simulator": {"active_plants": simulator.active_registry},
        }

    return app
