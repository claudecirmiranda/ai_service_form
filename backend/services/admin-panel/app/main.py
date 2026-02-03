from fastapi import FastAPI
from app.database import init_db

from app.users.routes import router as users_router
from app.categories.routes import router as categories_router
from app.forms.routes import router as forms_router
from app.workflows.routes import router as workflows_router
from app.bpm.routes import router as bpm_router
from app.auth.routes import router as auth_router
from app.core.error_handler import register_exception_handlers

from app.roles.routes import router as roles_router
from app.permissions.routes import router as permissions_router


import os
print("### DATABASE_URL carregada:", os.getenv("DATABASE_URL"))

app = FastAPI(title="Admin Panel")

register_exception_handlers(app)

@app.on_event("startup")
async def startup():
    await init_db()

# registrando rotas
app.include_router(users_router, prefix="/users", tags=["Users"])
app.include_router(categories_router, prefix="/categories", tags=["Categories"])
app.include_router(forms_router, prefix="/forms", tags=["Forms"])
app.include_router(workflows_router, prefix="/workflows", tags=["Workflows"])
app.include_router(bpm_router, prefix="/bpm", tags=["BPM"])
app.include_router(auth_router, prefix="/auth", tags=["Auth"])
app.include_router(roles_router, prefix="/roles", tags=["Roles"])
app.include_router(permissions_router, prefix="/permissions", tags=["Permissions"])