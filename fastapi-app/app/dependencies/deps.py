"""
Dependency Management (requirement 8).

FastAPI's Depends() system lets route handlers declare what they need and have
FastAPI construct + inject it per-request, rather than reaching for global objects.
Examples demonstrated here:
  1. Database session (get_db / get_async_db, re-exported from app.database)
  2. A real authentication dependency (get_current_user) - decodes a JWT from the
     Authorization header and injects the User row it belongs to.
  3. A role-guard dependency built on top of it (require_admin).
  4. A shared service dependency (get_settings_dep) - same Settings object reused
     across the whole app without re-reading environment variables each time.
"""
from app.database.db import get_db  # re-exported for convenience
from app.database.async_db import get_async_db  # re-exported for convenience
from app.config import get_settings, Settings
from app.utils.auth import get_current_user, require_admin  # re-exported for convenience


def get_settings_dep() -> Settings:
    return get_settings()
