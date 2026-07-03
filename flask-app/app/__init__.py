import os
from flask import Flask
from flask_cors import CORS
from app.config import config_by_name
from app.database.db import init_db
from app.routes import register_routes
from app.utils.logger import configure_logging
from app.utils.errors import AppError
from app.utils.response import error_response


def create_app(env=None):
    env = env or os.environ.get("FLASK_ENV", "development")
    app = Flask(__name__)
    app.config.from_object(config_by_name[env])

    configure_logging(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=False)
    init_db(app)
    register_routes(app)

    @app.errorhandler(AppError)
    def handle_app_error(err):
        app.logger.warning("AppError: %s", err.message)
        return error_response(err.message, err.status_code, err.errors)

    @app.errorhandler(404)
    def handle_404(err):
        return error_response("Resource not found", 404)

    @app.errorhandler(405)
    def handle_405(err):
        return error_response("Method not allowed", 405)

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        app.logger.exception("Unhandled exception")
        return error_response("Internal server error", 500)

    @app.get("/health")
    def health():
        return {"status": "ok"}, 200

    app.logger.info("Flask app created (env=%s)", env)
    return app
