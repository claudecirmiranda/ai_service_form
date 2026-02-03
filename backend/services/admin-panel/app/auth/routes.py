# app/auth/routes.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.users.service import UserService
from app.auth.jwt import create_token_for_user, verify_password


router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/login")
async def login(email: str, password: str, db: AsyncSession = Depends(get_db)):
    user = await UserService.get_by_email(db, email)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token_for_user(str(user.id))
    return {"access_token": token, "token_type": "bearer"}
