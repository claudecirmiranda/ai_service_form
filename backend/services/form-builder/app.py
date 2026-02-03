# backend\services\form-builder\app.py
from fastapi import FastAPI, UploadFile, APIRouter, Body, File, Form as FastAPIForm, HTTPException, Depends, Path

from fastapi.responses import StreamingResponse
import io

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Dict, Any
from datetime import datetime
import uuid
import logging

from database import SessionLocal, init_db
from models import Form as FormModel, Ticket, TicketHistory, TicketProgression as TicketProgressionModel, TicketAttachment
import crud, schemas
from schemas import TicketCreate, TicketProgressRequest, TicketProgressResponse, TicketCloseRequest, TicketCloseResponse, TicketAttachmentSchema, TicketAttachmentList, TicketAttachmentSchema

from new_schema import FormSchema

from fastapi.middleware.cors import CORSMiddleware

from ticket_attachments_service import (
    upload_ticket_attachment,
    get_ticket_attachments,
    download_ticket_attachment,
    delete_ticket_attachment
)

app = FastAPI(title="Form Builder Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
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

# --------------------------------
# Funções auxiliares de validação
# --------------------------------
def validate_data_against_schema(schema: FormSchema, data: Dict[str, Any]) -> Dict[str, str]:
    errors = {}
    for field in schema.fields:
        value = data.get(field.name)

        # valida obrigatoriedade
        if any(v.get("type") == "required" for v in (field.validations or [])) and value in (None, "", []):
            errors[field.name] = "Este campo é obrigatório"

        # valida minLength
        for v in (field.validations or []):
            if v.get("type") == "minLength":
                min_len = v.get("value", 0)
                if value and len(value) < min_len:
                    errors[field.name] = f"Deve ter pelo menos {min_len} caracteres"
    return errors

# util: serializador simples
def progression_to_dict(p: TicketProgressionModel) -> Dict[str, Any]:
    return {
        "id": str(p.id),
        "ticket_id": str(p.ticket_id),
        "step_name": p.step_name,
        "action": p.action,
        "performed_by": str(p.performed_by) if p.performed_by else None,
        "previous_status": p.previous_status,
        "new_status": p.new_status,
        "comments": p.comments,
        "metadata": p.extra_data,
        "created_at": p.created_at.isoformat() if p.created_at else None,
    }

# --- Endpoints ---

@app.get("/health")
async def health():
    return {"status": "ok", "service": "form-builder"}

@app.get("/forms", response_model=list[schemas.FormRead])
async def list_forms(db: AsyncSession = Depends(get_db)):
    return await crud.get_forms(db)

@app.post("/forms", response_model=schemas.FormRead)
async def add_form(form: schemas.FormCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_form(db, form)

@app.post("/forms/from-agent")
async def add_form_from_agent(form_schema: FormSchema, db: AsyncSession = Depends(get_db)):
    """
    Recebe schema vindo do Agent e adapta para persistência no banco
    """
    try:
        logging.info("Form recebido do frontend: %s", form_schema.dict())
        form = await crud.create_form_from_agent(db, form_schema)
        logging.info("Form criado com ID: %s", form.id)
        return {"success": True, "form": {"id": str(form.id), "name": form.name}}
    except Exception as e:
        logging.exception("Erro ao criar formulário")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/forms/{form_id}/schema", response_model=FormSchema)
async def get_form_schema(
    form_id: uuid.UUID = Path(..., description="ID do formulário"),
    db: AsyncSession = Depends(get_db)
):
    form = await db.get(FormModel, form_id)
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
    return FormSchema(**form.form_schema)

@app.post("/forms/{form_id}/validate")
async def validate_submission(
    submission: Dict[str, Any],
    form_id: uuid.UUID = Path(..., description="ID do formulário"),
    db: AsyncSession = Depends(get_db)
):
    form = await db.get(FormModel, form_id)
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    schema = FormSchema(**form.form_schema)
    errors = validate_data_against_schema(schema, submission)
    if errors:
        return {"success": False, "errors": errors}
    return {"success": True}

@app.put("/forms/{form_id}")
async def update_form(form_id: uuid.UUID, form_schema: FormSchema, db: AsyncSession = Depends(get_db)):
    """
    Atualiza o schema de um formulário existente.
    """
    try:
        updated_form = await crud.update_form(db, form_id, form_schema.dict())

        if not updated_form:
            raise HTTPException(status_code=404, detail="Formulário não encontrado")

        return {
            "success": True,
            "form": {
                "id": str(updated_form.id),
                "name": updated_form.name,
                "description": updated_form.description,
                "updated_at": updated_form.updated_at
            }
        }

    except Exception as e:
        logging.exception("Erro ao atualizar formulário")
        raise HTTPException(status_code=500, detail=str(e))
    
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
    form_data: Dict[str, Any] = Body(...),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket: Ticket | None = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket não encontrado")

    if not ticket.form_id:
        raise HTTPException(status_code=400, detail="Ticket não possui formulário associado")
    form = await db.get(FormModel, ticket.form_id)
    if not form:
        raise HTTPException(status_code=404, detail="Formulário não encontrado")

    schema = FormSchema(**form.form_schema)
    errors = validate_data_against_schema(schema, form_data)
    if errors:
        return {"success": False, "errors": errors}

    ticket.form_data = form_data
    ticket.updated_at = datetime.utcnow()
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)

    return {
        "success": True,
        "ticket_id": str(ticket.id),
        "ticket_number": ticket.ticket_number,
        "message": "Formulário submetido com sucesso!"
    }

# -------------------------------
# Listar tickets
# -------------------------------
@app.get("/tickets/", response_model=List[schemas.TicketListResponse])
async def list_tickets(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Ticket))
    tickets = result.scalars().all()
    return [
        schemas.TicketListResponse(
            ticket_id=str(t.id),
            ticket_number=t.ticket_number,
            title=t.title,
            status=t.status,
            created_at=t.created_at,
        )
        for t in tickets
    ]

# -------------------------------
# Consultar ticket
# -------------------------------
@app.get("/tickets/{ticket_id}", response_model=schemas.TicketDetailResponse)
async def get_ticket(ticket_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket não encontrado")

    history_result = await db.execute(
        select(TicketHistory).where(TicketHistory.ticket_id == ticket_id).order_by(TicketHistory.created_at)
    )
    history = history_result.scalars().all()

    return schemas.TicketDetailResponse(
        ticket_id=str(ticket.id),
        ticket_number=ticket.ticket_number,
        title=ticket.title,
        description=ticket.description,
        status=ticket.status,
        priority=ticket.priority,
        category_id=str(ticket.category_id) if ticket.category_id else None,
        form_id=str(ticket.form_id) if ticket.form_id else None,
        form_data=ticket.form_data,
        created_at=ticket.created_at,
        updated_at=ticket.updated_at,
        closed_at=ticket.closed_at,
        history=[
            schemas.TicketHistoryItem(
                id=str(h.id),
                action=h.action,
                performed_by=str(h.performed_by) if h.performed_by else None,
                previous_status=h.previous_status,
                new_status=h.new_status,
                comments=h.comments,
                metadata=h.extra_data,
                created_at=h.created_at,
            )
            for h in history
        ]
    )

# -------------------------------
# Acompanhamento / progresso
# -------------------------------
@app.get("/tickets/{ticket_id}/progressions", response_model=List[schemas.TicketProgressOut])
async def list_progressions(ticket_id: uuid.UUID = Path(...), db: AsyncSession = Depends(get_db)):
    res = await db.execute(
        select(TicketProgressionModel)
        .where(TicketProgressionModel.ticket_id == ticket_id)
        .order_by(TicketProgressionModel.created_at)
    )
    rows = res.scalars().all()
    return [schemas.TicketProgressOut(**progression_to_dict(r)) for r in rows]

@app.post("/tickets/{ticket_id}/progress", response_model=schemas.TicketProgressOut)
async def progress_ticket(ticket_id: uuid.UUID, payload: schemas.TicketProgressCreate, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = res.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket não encontrado")

    prev_status = ticket.status
    if payload.new_status:
        ticket.status = payload.new_status
        ticket.updated_at = datetime.utcnow()

    prog = TicketProgressionModel(
        ticket_id=ticket.id,
        step_name=payload.action,
        action=payload.action,
        performed_by=payload.performed_by,
        previous_status=prev_status,
        new_status=payload.new_status,
        comments=payload.comments,
        extra_data=payload.metadata or {}
    )
    db.add(prog)

    history = TicketHistory(
        ticket_id=ticket.id,
        action=payload.action,
        performed_by=payload.performed_by,
        previous_status=prev_status,
        new_status=ticket.status,
        comments=payload.comments,
        extra_data=payload.metadata or {},
    )
    db.add(history)
    db.add(ticket)

    await db.commit()
    await db.refresh(prog)

    return schemas.TicketProgressOut(**progression_to_dict(prog))

# -------------------------------
# Encerramento do ticket
# -------------------------------
@app.post("/tickets/{ticket_id}/close", response_model=schemas.TicketCloseResponse)
async def close_ticket(
    ticket_id: str,
    req: TicketCloseRequest,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket não encontrado")

    previous_status = ticket.status
    ticket.status = "closed"
    ticket.closed_at = datetime.utcnow()
    ticket.updated_at = datetime.utcnow()

    history = TicketHistory(
        ticket_id=ticket.id,
        action="closed",
        performed_by=req.closed_by,
        previous_status=previous_status,
        new_status="closed",
        comments=req.resolution,
        meta_data={"resolution": req.resolution},
    )
    db.add(history)
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)

    return TicketCloseResponse(
        success=True,
        ticket_id=str(ticket.id),
        ticket_number=ticket.ticket_number,
        new_status="closed",
        message="Ticket encerrado com sucesso!"
    )

# ------------------------
# Workflow Endpoints
# ------------------------
@app.post("/workflows/", response_model=schemas.WorkflowOut)
async def create_workflow_endpoint(
    workflow_in: schemas.WorkflowCreate, 
    db: AsyncSession = Depends(get_db)
):
    workflow = await crud.create_workflow(db=db, workflow_in=workflow_in)
    return schemas.WorkflowOut(
        id=str(workflow.id),
        name=workflow.name,
        description=workflow.description,
        form_id=str(workflow.ticket_id) if getattr(workflow, "ticket_id", None) else None,
        extra_data=workflow.extra_data,
        is_active=workflow.is_active,
        created_by=str(workflow.created_by) if workflow.created_by else None,
        created_at=workflow.created_at,
    )


@app.get("/workflows/", response_model=List[schemas.WorkflowOut])
async def list_workflows(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    workflows = await crud.get_workflows(db=db, skip=skip, limit=limit)
    return [
        schemas.WorkflowOut(
            id=str(w.id),
            name=w.name,
            description=w.description,
            form_id=str(w.ticket_id) if w.ticket_id else None,  # 👈 mapeando certo
            extra_data=w.extra_data,
            is_active=w.is_active,
            created_by=str(w.created_by) if w.created_by else None,
            created_at=w.created_at,
        )
        for w in workflows
    ]


@app.get("/workflows/{workflow_id}", response_model=schemas.WorkflowOut)
async def get_workflow_endpoint(workflow_id: str, db: AsyncSession = Depends(get_db)):
    workflow = await crud.get_workflow(db=db, workflow_id=workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return schemas.WorkflowOut(
        id=str(workflow.id),
        name=workflow.name,
        description=workflow.description,
        form_id=str(workflow.ticket_id) if workflow.ticket_id else None,  # 👈 mapeando certo
        extra_data=workflow.extra_data,
        is_active=workflow.is_active,
        created_by=str(workflow.created_by) if workflow.created_by else None,
        created_at=workflow.created_at,
    )


@app.get("/workflows/form/{form_id}", response_model=schemas.WorkflowWithStepsOut)
async def get_workflow_by_form_endpoint(form_id: str, db: AsyncSession = Depends(get_db)):
    workflow = await crud.get_workflow_by_form(db=db, ticket_id=form_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    steps = await crud.get_steps(db=db, workflow_id=str(workflow.id))

    return schemas.WorkflowWithStepsOut(
        id=str(workflow.id),
        name=workflow.name,
        description=workflow.description,
        form_id=str(workflow.ticket_id) if workflow.ticket_id else None,
        extra_data=workflow.extra_data,
        is_active=workflow.is_active,
        created_by=str(workflow.created_by) if workflow.created_by else None,
        created_at=workflow.created_at,
        steps=[
            schemas.WorkflowStepOut(
                id=str(step.id),
                workflow_id=str(step.workflow_id),
                step_number=step.step_number,
                name=step.name,
                action_type=step.action_type,
                required_role=step.required_role,
                timeout_hours=step.timeout_hours,
                extra_data=step.extra_data,
            )
            for step in steps
        ]
    )


@app.put("/workflows/{workflow_id}", response_model=schemas.WorkflowOut)
async def update_workflow_endpoint(
    workflow_id: str, workflow_in: schemas.WorkflowUpdate, db: AsyncSession = Depends(get_db)
):
    workflow = await crud.update_workflow(db=db, workflow_id=workflow_id, workflow_in=workflow_in)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return schemas.WorkflowOut(
        id=str(workflow.id),
        name=workflow.name,
        description=workflow.description,
        ticket_id=str(workflow.ticket_id) if workflow.ticket_id else None,
        extra_data=workflow.extra_data,
        is_active=workflow.is_active,
        created_by=str(workflow.created_by) if workflow.created_by else None,
        created_at=workflow.created_at,
    )


@app.delete("/workflows/{workflow_id}")
async def delete_workflow_endpoint(workflow_id: str, db: AsyncSession = Depends(get_db)):
    deleted = await crud.delete_workflow(db=db, workflow_id=workflow_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return {"deleted": True}


# ------------------------
# WorkflowStep Endpoints
# ------------------------
@app.post("/workflows/{workflow_id}/steps", response_model=schemas.WorkflowStepOut)
async def create_step_endpoint(
    workflow_id: str, step_in: schemas.WorkflowStepCreate, db: AsyncSession = Depends(get_db)
):
    workflow = await crud.get_workflow(db=db, workflow_id=workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    step = await crud.create_step(db=db, step_in=step_in, workflow_id=workflow_id)
    return schemas.WorkflowStepOut(
        id=str(step.id),
        workflow_id=str(step.workflow_id),
        step_number=step.step_number,
        name=step.name,
        action_type=step.action_type,
        timeout_hours=step.timeout_hours,
        extra_data=step.extra_data,
    )


@app.get("/workflows/{workflow_id}/steps", response_model=List[schemas.WorkflowStepOut])
async def list_steps_endpoint(workflow_id: str, db: AsyncSession = Depends(get_db)):
    steps = await crud.get_steps(db=db, workflow_id=workflow_id)
    return [
        schemas.WorkflowStepOut(
            id=str(s.id),
            workflow_id=str(s.workflow_id),
            step_number=s.step_number,
            name=s.name,
            action_type=s.action_type,
            timeout_hours=s.timeout_hours,
            extra_data=s.extra_data,
        )
        for s in steps
    ]


@app.get("/workflows/steps/{step_id}", response_model=schemas.WorkflowStepOut)
async def get_step_endpoint(step_id: str, db: AsyncSession = Depends(get_db)):
    step = await crud.get_step(db=db, step_id=step_id)
    if not step:
        raise HTTPException(status_code=404, detail="Step not found")
    return schemas.WorkflowStepOut(
        id=str(step.id),
        workflow_id=str(step.workflow_id),
        step_number=step.step_number,
        name=step.name,
        action_type=step.action_type,
        timeout_hours=step.timeout_hours,
        extra_data=step.extra_data,
    )


@app.put("/workflows/steps/{step_id}", response_model=schemas.WorkflowStepOut)
async def update_step_endpoint(
    step_id: str, step_in: schemas.WorkflowStepUpdate, db: AsyncSession = Depends(get_db)
):
    step = await crud.update_step(db=db, step_id=step_id, step_in=step_in)
    if not step:
        raise HTTPException(status_code=404, detail="Step not found")
    return schemas.WorkflowStepOut(
        id=str(step.id),
        workflow_id=str(step.workflow_id),
        step_number=step.step_number,
        name=step.name,
        action_type=step.action_type,
        timeout_hours=step.timeout_hours,
        extra_data=step.extra_data,
    )


@app.delete("/workflows/steps/{step_id}")
async def delete_step_endpoint(step_id: str, db: AsyncSession = Depends(get_db)):
    deleted = await crud.delete_step(db=db, step_id=step_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Step not found")
    return {"deleted": True}


# ------------------------
# Ticket Attachments Endpoints
# ------------------------

@app.post(
    "/tickets/{ticket_id}/attachments",
    response_model=TicketAttachmentSchema
)
async def upload_attachment(
    ticket_id: str = Path(..., description="ID do ticket"),
    file: UploadFile = File(..., description="Arquivo para upload"),
    uploaded_by: str = FastAPIForm(..., description="UUID do usuário que fez upload"),
    form_field_name: str = FastAPIForm(None, description="Nome do campo do formulário"),
    description: str = FastAPIForm(None, description="Descrição do arquivo"),
    db: AsyncSession = Depends(get_db)
):
    """
    Faz upload de um arquivo e cria registro de attachment
    """
    try:
        print(f"📎 [UPLOAD] Recebendo arquivo: {file.filename}")
        print(f"   Ticket ID: {ticket_id}")
        print(f"   Uploaded by: {uploaded_by}")
        print(f"   Field name: {form_field_name}")
        print(f"   Content type: {file.content_type}")
        
        attachment = await upload_ticket_attachment(
            db=db,
            ticket_id=ticket_id,
            uploaded_by=uploaded_by,
            file=file,
            form_field_name=form_field_name,
            description=description
        )
        
        print(f"✅ [UPLOAD] Arquivo salvo com sucesso: {attachment.id}")
        return attachment
        
    except Exception as e:
        print(f"❌ [UPLOAD] Erro: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


# ATUALIZE TAMBÉM O ENDPOINT DE DOWNLOAD:

@app.get("/attachments/{attachment_id}/download")
async def download_attachment(
    attachment_id: str = Path(..., description="ID do attachment"),
    db: AsyncSession = Depends(get_db)
):
    """
    Faz download do arquivo anexado
    """
    try:
        print(f"⬇️  [DOWNLOAD] Buscando attachment: {attachment_id}")
        
        storage_file = await download_ticket_attachment(db=db, attachment_id=attachment_id)

        # Se file_path é BytesIO, usa diretamente, senão abre o arquivo local
        if isinstance(storage_file.file_path, io.BytesIO):
            file_stream = storage_file.file_path
        else:
            # Para LocalStorage ou paths de arquivo
            if hasattr(storage_file, 'file_path') and isinstance(storage_file.file_path, (str, bytes)):
                file_stream = io.BytesIO(open(storage_file.file_path, "rb").read())
            else:
                file_stream = storage_file.file_path

        print(f"✅ [DOWNLOAD] Arquivo encontrado, enviando...")
        
        return StreamingResponse(
            file_stream,
            media_type=storage_file.mime_type or "application/octet-stream",
            headers={
                "Content-Disposition": f"attachment; filename={attachment_id}",
                "Content-Type": storage_file.mime_type or "application/octet-stream"
            }
        )
        
    except Exception as e:
        print(f"❌ [DOWNLOAD] Erro: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=404, detail=str(e))


@app.get(
    "/tickets/{ticket_id}/attachments",
    response_model=TicketAttachmentList
)
async def list_ticket_attachments(
    ticket_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Lista todos os attachments de um ticket
    """
    attachments = await get_ticket_attachments(db, ticket_id)
    return {"attachments": attachments}

@app.delete("/attachments/{attachment_id}")
async def delete_attachment(
    attachment_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Soft delete de um attachment
    """
    success = await delete_ticket_attachment(db=db, attachment_id=attachment_id)
    if success:
        return {"detail": "Attachment deletado com sucesso"}
    raise HTTPException(status_code=500, detail="Erro ao deletar attachment")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)