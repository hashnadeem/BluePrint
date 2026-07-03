import logging
import os
from logging.handlers import RotatingFileHandler


def configure_logging(app):
    """Configures application logging: console handler + rotating file handlers
    for general app logs and a dedicated error log."""
    log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs")
    os.makedirs(log_dir, exist_ok=True)

    log_level = getattr(logging, app.config.get("LOG_LEVEL", "INFO").upper(), logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    # General application log (rotates at 1MB, keeps 3 backups)
    app_handler = RotatingFileHandler(os.path.join(log_dir, "app.log"), maxBytes=1_000_000, backupCount=3)
    app_handler.setFormatter(formatter)
    app_handler.setLevel(log_level)

    # Dedicated error log
    error_handler = RotatingFileHandler(os.path.join(log_dir, "error.log"), maxBytes=1_000_000, backupCount=3)
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.ERROR)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(log_level)

    app.logger.handlers.clear()
    app.logger.addHandler(app_handler)
    app.logger.addHandler(error_handler)
    app.logger.addHandler(console_handler)
    app.logger.setLevel(log_level)

    app.logger.info("Logging configured. Level=%s", app.config.get("LOG_LEVEL"))
