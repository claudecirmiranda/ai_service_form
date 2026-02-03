# app/auth/jwt.py

import os
from datetime import datetime, timedelta
from jose import jwt, JWTError
from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer

from passlib.context import CryptContext

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import User, Permission, Role, role_permissions, user_roles

# -----------------------------
# CONFIG
# -----------------------------

JWT_SECRET = os.getenv("JWT_SECRET")
JWT_ALG = os.getenv("JWT_ALGORITHM", "HS256")
EXPIRES_MINUTES = int(os.getenv("JWT_EXPIRES_MINUTES", 120))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# -----------------------------
# JWT CREATION
# -----------------------------

def create_token_for_user(user_id: str, extra: dict | None = None) -> str:
    payload = {"sub": str(user_id)}

    if extra:
        payload.update(extra)

    expire = datetime.utcnow() + timedelta(minutes=EXPIRES_MINUTES)
    payload["exp"] = expire

    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)
    return token

# -----------------------------
# CURRENT USER
# -----------------------------

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
):
    # Decode token
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token payload")

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    # Load user
    q_user = await db.execute(select(User).where(User.id == user_id))
    user = q_user.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="User inactive")

    # Load user permissions (flatten roles → permissions)
    q_perms = await db.execute(
        select(Permission.name)
        .select_from(Role)
        .join(role_permissions)
        .join(Permission, Permission.id == role_permissions.c.permission_id)
        .join(user_roles)
        .where(user_roles.c.user_id == user.id)
    )

    # Attach permissions dynamically
    user.permissions = {row[0] for row in q_perms.all()}

    return user

# -----------------------------
# PERMISSIONS
# -----------------------------

def user_has_permission(user: User, permission_name: str) -> bool:
    # Admin bypass
    if getattr(user, "role", "") == "admin":
        return True

    return permission_name in getattr(user, "permissions", set())

# -----------------------------
# PASSWORD UTILITIES
# -----------------------------

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def hash_password(password: str) -> str:
    return pwd_context.hash(password)
