from fastapi import FastAPI, Depends, HTTPException, Path
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Dict, Any
from datetime import datetime
import uuid

from database import SessionLocal, init_db
from models import Form, Ticket
import crud, schemas
from schemas import FormSchema, TicketCreate

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Form Builder Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Dependency ---
async def get_db():
    async with SessionLocal() as session:
        yield session

# --- Startup ---
@app.on_event("startup")
async def startup():
    await init_db()


# --- ENDPOINTS ---

@app.get("/health")
async def health():
    return {"status": "ok", "service": "form-builder"}

@app.get("/forms", response_model=list[schemas.FormRead])
async def list_forms(db: AsyncSession = Depends(get_db)):
    return await crud.get_forms(db)

#@app.post("/forms", response_model=schemas.FormRead)
#async def add_form(form: schemas.FormCreate, db: AsyncSession = Depends(get_db)):
#    return await crud.create_form(db, form)

@app.post("/forms/from-agent")
async def add_form_from_agent(form_schema: FormSchema, db: AsyncSession = Depends(get_db)):
    try:
        form = await crud.create_form_from_agent(db, form_schema)
        return {"success": True, "form": {"id": form.id, "name": form.name}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- Renderizar schema ---
@app.get("/forms/{form_id}/schema", response_model=FormSchema)
async def get_form_schema(
    form_id: uuid.UUID = Path(..., description="ID do formulário"),  # ✅ use UUID
    db: AsyncSession = Depends(get_db)
):
    form = await db.get(Form, form_id)
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    # Deixe o Pydantic validar e converter corretamente
    return FormSchema(**form.form_schema)

# --- Validar submissão ---
@app.post("/forms/{form_id}/validate")
async def validate_submission(
    submission: Dict[str, Any],
    form_id: uuid.UUID = Path(..., description="ID do formulário"),  # ✅ use UUID
    db: AsyncSession = Depends(get_db)
):
    form = await db.get(Form, form_id)
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    schema = form.form_schema
    fields = schema.get("fields", [])
    errors = []

    for field in fields:
        field_id = field.get("id") or field.get("name")
        validations = field.get("validations", [])
        value = submission.get(field_id)

        for rule in validations:
            rtype = rule.get("type")
            rvalue = rule.get("value")
            message = rule.get("message", "Valor inválido")

            if rtype == "required" and (value is None or value == ""):
                errors.append({"field": field_id, "message": message})
            elif rtype == "min" and value is not None and value < rvalue:
                errors.append({"field": field_id, "message": message})
            elif rtype == "max" and value is not None and value > rvalue:
                errors.append({"field": field_id, "message": message})

    if errors:
        return {"success": False, "errors": errors}

    return {"success": True}

# -------------------------------
# Endpoint para criar ticket
# -------------------------------
@app.post("/tickets/")
async def create_ticket(payload: TicketCreate, db: AsyncSession = Depends(get_db)):
    ticket = Ticket(
        title=payload.title,
        description=payload.description,
        category_id=payload.category_id,
        requester_id=payload.requester_id,
        form_id=payload.form_id,
        priority=payload.priority,
        status=payload.status
    )
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)
    return {
        "id": str(ticket.id),
        "ticket_number": ticket.ticket_number,
        "title": ticket.title,
        "status": ticket.status
    }

# -------------------------------
# Endpoint de submissão do formulário
# -------------------------------
@app.post("/tickets/{ticket_id}/submit-form")
async def submit_form(
    ticket_id: uuid.UUID,
    form_data: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    # 1) Ticket
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket: Ticket | None = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket não encontrado")

    # 2) Form associado
    if not ticket.form_id:
        raise HTTPException(status_code=400, detail="Ticket não possui formulário associado")
    form = await db.get(Form, ticket.form_id)
    if not form:
        raise HTTPException(status_code=404, detail="Formulário não encontrado")

    schema = FormSchema(**form.form_schema)

    # 3) Validações básicas (required, min, max)
    errors = []
    for field in schema.fields:
        value = form_data.get(field.name)  # o agent usa .name como chave
        # required
        if any(v.type == "required" for v in (field.validations or [])) and value in (None, "", []):
            errors.append({"field": field.name, "message": f"{field.label or field.name} é obrigatório"})
        # min/max (para number)
        for v in (field.validations or []):
            if v.type == "min" and value is not None and value < v.value:
                errors.append({"field": field.name, "message": f"Mínimo {v.value}"})
            if v.type == "max" and value is not None and value > v.value:
                errors.append({"field": field.name, "message": f"Máximo {v.value}"})

    if errors:
        return {"success": False, "errors": errors}

    # 4) Persistência
    ticket.form_data = form_data
    ticket.updated_at = datetime.utcnow()  # simples; pode trocar para timezone-aware se preferir
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)

    return {
        "success": True,
        "ticket_id": str(ticket.id),
        "ticket_number": ticket.ticket_number,
        "message": "Formulário submetido com sucesso!"
    }
