# app/seed.py
import asyncio
import os
import uuid
from app.database import SessionLocal, engine
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import User, Role, Permission, role_permissions, user_roles
from passlib.context import CryptContext

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")

DEFAULT_ROLES = [
    ("admin", "Full administrator (system)"),
    ("manager", "Manager: manage users and content"),
    ("editor", "Editor: manage forms and categories"),
    ("viewer", "Read-only")
]

DEFAULT_PERMISSIONS = [
    "users:create","users:read","users:update","users:delete",
    "roles:create","roles:read","roles:delete",
    "permissions:create","permissions:read",
    "forms:create","forms:read","forms:update","forms:delete",
    "categories:create","categories:read","categories:update","categories:delete",
]

async def run_seed(admin_email="admin@example.com", admin_password="admin123"):
    async with AsyncSession(engine) as session:
        # create permissions
        existing = await session.execute(select(Permission))
        existing_perms = {p.name for p in existing.scalars().all()}
        perm_objs = {}
        for pname in DEFAULT_PERMISSIONS:
            if pname not in existing_perms:
                p = Permission(name=pname, description=None)
                session.add(p)
                await session.flush()
                perm_objs[pname] = p
        # refresh all perms
        await session.commit()

        # ensure roles exist
        existing_roles = {r.name: r for r in (await session.execute(select(Role))).scalars().all()}
        for name, desc in DEFAULT_ROLES:
            if name not in existing_roles:
                r = Role(name=name, description=desc, is_system=(name=="admin"))
                session.add(r)
                await session.flush()
                existing_roles[name] = r
        await session.commit()

        # assign all permissions to admin role
        admin_role = existing_roles["admin"]
        perms = (await session.execute(select(Permission))).scalars().all()
        admin_role.permissions = perms
        session.add(admin_role)
        await session.commit()

        # create admin user if not exists
        q = await session.execute(select(User).where(User.email == admin_email))
        admin_u = q.scalar_one_or_none()
        if not admin_u:
            admin_u = User(
                email=admin_email,
                password_hash=pwd.hash(admin_password),
                full_name="System Administrator",
                role="admin",
                is_active=True
            )
            admin_u.roles = [admin_role]
            session.add(admin_u)
            await session.commit()
        else:
            # ensure role assigned
            if admin_role not in admin_u.roles:
                admin_u.roles.append(admin_role)
                session.add(admin_u)
                await session.commit()

if __name__ == "__main__":
    # quick run for local usage
    asyncio.run(run_seed())
