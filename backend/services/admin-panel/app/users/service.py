# app/users/service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from passlib.context import CryptContext
from app.models import User
from app.users.schemas import UserCreate, UserUpdate

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserService:

    @staticmethod
    async def create_user(db: AsyncSession, data: UserCreate):
        hashed = pwd.hash(data.password)
        new_user = User(
            full_name=data.full_name,
            email=data.email,
            password_hash=hashed,
            role=data.role
        )
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        return new_user

    @staticmethod
    async def get_all_users(db: AsyncSession):
        result = await db.execute(select(User))
        return result.scalars().all()

    @staticmethod
    async def get_user_by_id(db: AsyncSession, user_id: UUID):
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_email(db: AsyncSession, email: str):
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    @staticmethod
    async def update_user(db: AsyncSession, user_id: UUID, data: UserUpdate):
        user = await UserService.get_user_by_id(db, user_id)
        if not user:
            return None

        if data.full_name:
            user.full_name = data.full_name
        if data.email:
            user.email = data.email
        if data.role:
            user.role = data.role
        if data.password:
            user.password_hash = pwd.hash(data.password)

        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def delete_user(db: AsyncSession, user_id: UUID):
        user = await UserService.get_user_by_id(db, user_id)
        if not user:
            return False
        await db.delete(user)
        await db.commit()
        return True
