# app/roles/routes.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import Role, Permission
from pydantic import BaseModel
from uuid import UUID
from app.auth.dependencies import requires_permission
from sqlalchemy import select

router = APIRouter(prefix="/roles", tags=["roles"])

class RoleCreate(BaseModel):
    name: str
    description: str | None = None
    permission_ids: list[UUID] | None = []

@router.post("/", dependencies=[Depends(requires_permission("roles:create"))])
async def create_role(payload: RoleCreate, db: AsyncSession = Depends(get_db)):
    r = Role(name=payload.name, description=payload.description)
    if payload.permission_ids:
        perms = []
        for pid in payload.permission_ids:
            q = await db.execute(select(Permission).where(Permission.id == pid))
            p = q.scalar_one_or_none()
            if p:
                perms.append(p)
        r.permissions = perms
    db.add(r)
    await db.commit()
    await db.refresh(r)
    return {"id": str(r.id), "name": r.name}

@router.get("/", dependencies=[Depends(requires_permission("roles:read"))])
async def list_roles(db: AsyncSession = Depends(get_db)):
    q = await db.execute(select(Role))
    return q.scalars().all()

@router.get("/{role_id}", dependencies=[Depends(requires_permission("roles:read"))])
async def get_role(role_id: UUID, db: AsyncSession = Depends(get_db)):
    q = await db.execute(select(Role).where(Role.id == role_id))
    role = q.scalar_one_or_none()
    if not role:
        raise HTTPException(404, "Role not found")
    return role

@router.delete("/{role_id}", dependencies=[Depends(requires_permission("roles:delete"))])
async def delete_role(role_id: UUID, db: AsyncSession = Depends(get_db)):
    q = await db.execute(select(Role).where(Role.id == role_id))
    r = q.scalar_one_or_none()
    if not r:
        raise HTTPException(404, "Not found")
    await db.delete(r)
    await db.commit()
    return {"status": "deleted"}
