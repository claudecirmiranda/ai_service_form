from fastapi import FastAPI
from database import init_db

app = FastAPI(title="Form Service")  # altere o nome para cada serviço

@app.on_event("startup")
async def on_startup():
    await init_db()

@app.get("/health")
async def health():
    return {"status": "ok", "service": "form-service"}  # altere o nome para cada serviço