# app/auth/dependencies.py
from fastapi import Depends, HTTPException
from app.auth.jwt import get_current_user, user_has_permission

def requires_permission(permission_name: str):
    async def _dependency(user = Depends(get_current_user)):
        if not user_has_permission(user, permission_name):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user
    return _dependency
