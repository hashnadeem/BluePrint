"""
Background task execution for Flask.

Flask (WSGI, synchronous) has no built-in async task runner. In a production system
this would be backed by Celery or RQ with a Redis/RabbitMQ broker. For this assessment
we demonstrate the same *pattern* (fire-and-forget work that doesn't block the response)
using a ThreadPoolExecutor, running each job inside the Flask app context so it can
safely use the DB session.
"""
import logging
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger("app.background")

_executor = ThreadPoolExecutor(max_workers=4)


def run_in_background(app, func, *args, **kwargs):
    """Submits `func(*args, **kwargs)` to run on a worker thread, inside the given
    Flask app's context, and logs success/failure."""

    def _wrapped():
        with app.app_context():
            try:
                func(*args, **kwargs)
            except Exception:
                logger.exception("Background task '%s' failed", getattr(func, "__name__", func))

    _executor.submit(_wrapped)
