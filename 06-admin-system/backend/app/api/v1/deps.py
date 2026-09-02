"""路由公共依赖的出口，方便其他模块统一引用。"""

from ...core.security import get_current_user, require_admin, require_permission
from ...db.session import get_db

__all__ = ["get_current_user", "require_admin", "require_permission", "get_db"]
