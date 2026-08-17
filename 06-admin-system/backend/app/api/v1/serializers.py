"""ORM 对象 -> Schema 的转换函数。"""

from ...models.user import User
from ...schemas import RoleBrief, UserOut


def user_to_out(user: User) -> UserOut:
    """把 User ORM 对象转成接口输出的 UserOut。

    手动转换而不是直接 model_validate，是因为 roles 和 org 是关联对象，
    直接转换容易触发懒加载，结构也不够直观。
    """
    return UserOut(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        email=user.email,
        is_active=user.is_active,
        org_id=user.org_id,
        org_name=user.org.name if user.org else None,
        roles=[RoleBrief(id=role.id, name=role.name, code=role.code) for role in user.roles],
        created_at=user.created_at,
    )
