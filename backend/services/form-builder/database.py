# backend\services\form-builder\database.py

import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
#from models import User, TicketCategory, Form, FormField



DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://admin:admin123@192.168.1.10:5432/ticket_system"
)

Base = declarative_base()

engine = create_async_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        # Apenas garante que a conexão está ok
        #await conn.run_sync(lambda _: None)
        # cria todas as tabelas na ordem correta
        await conn.run_sync(Base.metadata.create_all)