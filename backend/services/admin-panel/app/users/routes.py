# app/users/routes.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.database import get_db
from app.users.schemas import UserCreate, UserUpdate, UserOut
from app.users.service import UserService
from app.auth.jwt import get_current_user
from app.auth.dependencies import requires_permission


router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/", response_model=list[UserOut], dependencies=[Depends(requires_permission("users:read"))])
async def list_users(db: AsyncSession = Depends(get_db)):
    return await UserService.get_all_users(db)

@router.post("/", response_model=UserOut)
async def create_user(data: UserCreate, db: AsyncSession = Depends(get_db)):
    return await UserService.create_user(db, data)

@router.get("/{user_id}", response_model=UserOut)
async def get_user(user_id: UUID, db: AsyncSession = Depends(get_db)):
    user = await UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(404, "User not found")
    return user

@router.put("/{user_id}", response_model=UserOut)
async def update_user(user_id: UUID, data: UserUpdate, db: AsyncSession = Depends(get_db)):
    user = await UserService.update_user(db, user_id, data)
    if not user:
        raise HTTPException(404, "User not found")
    return user

@router.delete("/{user_id}")
async def delete_user(user_id: UUID, db: AsyncSession = Depends(get_db)):
    ok = await UserService.delete_user(db, user_id)
    if not ok:
        raise HTTPException(404, "User not found")
    return {"message": "User deleted"}
