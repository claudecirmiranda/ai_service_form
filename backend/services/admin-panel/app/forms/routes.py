from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_db
from app.models import Form

router = APIRouter()

@router.get("/")
async def list_forms(db: AsyncSession = Depends(get_db)):
    result = await db.execute(Form.__table__.select())
    return result.mappings().all()
