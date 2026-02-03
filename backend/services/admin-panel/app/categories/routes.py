from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_db
from app.models import TicketCategory

router = APIRouter()

@router.post("/")
async def create_category(payload: dict, db: AsyncSession = Depends(get_db)):
    category = TicketCategory(**payload)
    db.add(category)
    await db.commit()
    return {"status": "ok", "id": str(category.id)}

@router.get("/")
async def list_categories(db: AsyncSession = Depends(get_db)):
    result = await db.execute(TicketCategory.__table__.select())
    return result.mappings().all()
