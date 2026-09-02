"""组织架构管理接口。"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...db.session import get_db
from ...models.org import Organization
from ...models.user import User
from ...schemas import OrgCreate, OrgOut, OrgUpdate
from ...utils.tree import build_tree
from .deps import require_admin, require_permission

router = APIRouter(prefix="/orgs", tags=["组织管理"])


def org_to_dict(org: Organization) -> dict:
    """把 ORM 对象转成可组树的字典。"""
    return {
        "id": org.id,
        "name": org.name,
        "parent_id": org.parent_id,
        "sort_order": org.sort_order,
        "created_at": org.created_at,
    }


@router.get("/tree", response_model=list[OrgOut])
def org_tree(db: Session = Depends(get_db), _: User = Depends(require_admin)) -> list[OrgOut]:
    """组织架构树。"""
    orgs = db.scalars(select(Organization).order_by(Organization.sort_order)).all()
    tree = build_tree([org_to_dict(org) for org in orgs])
    return [OrgOut.model_validate(node) for node in tree]


@router.post("", response_model=OrgOut, status_code=status.HTTP_201_CREATED)
def create_org(payload: OrgCreate, db: Session = Depends(get_db), _: User = Depends(require_permission("system:org:create"))) -> OrgOut:
    """新增组织节点。"""
    if db.scalar(select(Organization).where(Organization.name == payload.name)):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="组织名称已存在")
    org = Organization(**payload.model_dump())
    db.add(org)
    db.commit()
    return OrgOut.model_validate(org_to_dict(org))


@router.put("/{org_id}", response_model=OrgOut)
def update_org(
    org_id: int,
    payload: OrgUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("system:org:update")),
) -> OrgOut:
    """修改组织节点。"""
    org = db.get(Organization, org_id)
    if org is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="组织不存在")
    if payload.parent_id == org.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="组织不能成为自己的子节点")
    for field, value in payload.model_dump().items():
        setattr(org, field, value)
    db.commit()
    return OrgOut.model_validate(org_to_dict(org))


@router.delete("/{org_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_org(org_id: int, db: Session = Depends(get_db), _: User = Depends(require_permission("system:org:delete"))) -> None:
    """删除组织节点：有子节点或用户时禁止删除。"""
    org = db.get(Organization, org_id)
    if org is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="组织不存在")
    if db.scalar(select(Organization).where(Organization.parent_id == org_id)):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="请先删除子组织")
    if db.scalar(select(User).where(User.org_id == org_id)):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="该组织下还有用户")
    db.delete(org)
    db.commit()
