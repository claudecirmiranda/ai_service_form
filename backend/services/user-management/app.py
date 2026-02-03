from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database import SessionLocal, init_db
import crud, schemas

app = FastAPI(title="User Management Service")

async def get_db():
    async with SessionLocal() as session:
        yield session

@app.on_event("startup")
async def startup():
    await init_db()

@app.get("/health")
async def health():
    return {"status": "ok", "service": "user-management"}

@app.get("/users", response_model=list[schemas.UserRead])
async def list_users(db: AsyncSession = Depends(get_db)):
    return await crud.get_users(db)

@app.post("/users", response_model=schemas.UserRead)
async def add_user(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_user(db, user)