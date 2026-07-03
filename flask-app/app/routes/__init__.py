from .user_routes import bp as users_bp
from .project_routes import bp as projects_bp
from .task_routes import bp as tasks_bp
from .comment_routes import bp as comments_bp, bp_root as comments_root_bp
from .report_routes import bp as reports_bp
from .auth_routes import bp as auth_bp
from .admin_routes import bp as admin_bp


def register_routes(app):
    app.register_blueprint(users_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(comments_bp)
    app.register_blueprint(comments_root_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
