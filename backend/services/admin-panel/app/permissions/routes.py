# app/permissions/routes.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import Permission
from pydantic import BaseModel
from uuid import UUID
from app.auth.dependencies import requires_permission
from sqlalchemy import select

router = APIRouter(prefix="/permissions", tags=["permissions"])

class PermissionCreate(BaseModel):
    name: str
    description: str | None = None

@router.post("/", dependencies=[Depends(requires_permission("permissions:create"))])
async def create_permission(payload: PermissionCreate, db: AsyncSession = Depends(get_db)):
    p = Permission(name=payload.name, description=payload.description)
    db.add(p)
    await db.commit()
    await db.refresh(p)
    return {"id": str(p.id), "name": p.name}

@router.get("/", dependencies=[Depends(requires_permission("permissions:read"))])
async def list_permissions(db: AsyncSession = Depends(get_db)):
    q = await db.execute(select(Permission))
    return q.scalars().all()
