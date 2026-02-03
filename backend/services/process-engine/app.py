from fastapi import FastAPI
from database import init_db

app = FastAPI(title="Process Engine")  # altere o nome para cada serviço

@app.on_event("startup")
async def on_startup():
    await init_db()

@app.get("/health")
async def health():
    return {"status": "ok", "service": "process-engine"}  # altere o nome para cada serviço