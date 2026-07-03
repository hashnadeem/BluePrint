from .user_routes import router as users_router
from .project_routes import router as projects_router
from .task_routes import router as tasks_router
from .comment_routes import router as comments_router
from .report_routes import router as reports_router
from .async_task_routes import router as async_tasks_router
from .async_report_routes import router as async_reports_router
from .auth_routes import router as auth_router
from .admin_routes import router as admin_router


def register_routers(app):
    app.include_router(auth_router)
    app.include_router(admin_router)
    app.include_router(users_router)
    app.include_router(projects_router)
    app.include_router(tasks_router)
    app.include_router(comments_router)
    app.include_router(reports_router)
    app.include_router(async_tasks_router)
    app.include_router(async_reports_router)
