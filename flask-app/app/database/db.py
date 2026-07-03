from flask_sqlalchemy import SQLAlchemy

# Single SQLAlchemy instance shared across the app (initialized in app factory)
db = SQLAlchemy()


def init_db(app):
    """Bind the db instance to the Flask app and create tables if they don't exist."""
    db.init_app(app)
    with app.app_context():
        # Import models here so they're registered on the metadata before create_all
        from app.models import user, project, task, comment, tag  # noqa: F401
        db.create_all()
