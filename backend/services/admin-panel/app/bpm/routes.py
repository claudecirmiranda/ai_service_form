from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_db
from app.models import BPMNProcess

router = APIRouter()

@router.get("/")
async def list_bpm(db: AsyncSession = Depends(get_db)):
    result = await db.execute(BPMNProcess.__table__.select())
    return result.mappings().all()
