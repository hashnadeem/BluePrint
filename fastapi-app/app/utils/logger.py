import logging
import os
from logging.handlers import RotatingFileHandler


def configure_logging(log_level: str = "INFO"):
    log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs")
    os.makedirs(log_dir, exist_ok=True)

    level = getattr(logging, log_level.upper(), logging.INFO)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")

    app_handler = RotatingFileHandler(os.path.join(log_dir, "app.log"), maxBytes=1_000_000, backupCount=3)
    app_handler.setFormatter(formatter)
    app_handler.setLevel(level)

    error_handler = RotatingFileHandler(os.path.join(log_dir, "error.log"), maxBytes=1_000_000, backupCount=3)
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.ERROR)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(level)

    root_logger = logging.getLogger("app")
    root_logger.handlers.clear()
    root_logger.addHandler(app_handler)
    root_logger.addHandler(error_handler)
    root_logger.addHandler(console_handler)
    root_logger.setLevel(level)
    root_logger.propagate = False

    root_logger.info("Logging configured. Level=%s", log_level)
    return root_logger
