# backend\services\form-builder\crud.py
import logging

import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql import func

from models import Form, TicketCategory, Workflow, WorkflowStep, TicketAttachment
from schemas import FormSchema, WorkflowCreate, WorkflowUpdate, WorkflowStepCreate, WorkflowStepUpdate
from datetime import datetime

# Serializa o schema convertendo UUIDs em strings
def serialize_form_schema(schema_dict):
    def convert_uuid(obj):
        if isinstance(obj, uuid.UUID):
            return str(obj)
        if isinstance(obj, dict):
            return {k: convert_uuid(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [convert_uuid(v) for v in obj]
        return obj
    return convert_uuid(schema_dict)

# ------------------------
# Form CRUD
# ------------------------
async def create_form_from_agent(db: AsyncSession, form_schema: FormSchema):
    metadata = getattr(form_schema, "metadata", {}) or {}
    category_name = metadata.get("category") if isinstance(metadata, dict) else None

    category_id = None
    if category_name:
        result = await db.execute(
            select(TicketCategory.id).where(func.lower(TicketCategory.name) == category_name.lower())
        )
        category_id = result.scalar_one_or_none()

    db_form = Form(
        id=uuid.uuid4(),
        name=form_schema.name,
        description=form_schema.description,
        form_schema=serialize_form_schema(form_schema.dict()),
        created_by=form_schema.created_by,
        category_id=category_id
    )
    db.add(db_form)
    await db.commit()
    await db.refresh(db_form)
    return db_form

async def get_forms(db: AsyncSession) -> List[Form]:
    result = await db.execute(select(Form))
    return result.scalars().all()

async def get_form_by_id(db: AsyncSession, form_id: uuid.UUID) -> Optional[Form]:
    """
    Retorna um formulário específico pelo seu ID.
    """
    result = await db.execute(select(Form).where(Form.id == form_id))
    return result.scalar_one_or_none()

async def update_form(db: AsyncSession, form_id: uuid.UUID, form_update: dict) -> Optional[Form]:
    """
    Atualiza um formulário existente
    """
    logging.info("=== update_form chamado ===")
    logging.info("form_id: %s", form_id)
    logging.info("Dados recebidos para update: %s", form_update)

    form = await get_form_by_id(db, form_id)
    if not form:
        logging.warning("Formulário não encontrado para ID: %s", form_id)
        return None

    # Atualizar campos simples existentes na tabela
    for field in ['name', 'description', 'created_by', 'category_id']:
        if field in form_update:
            old_value = getattr(form, field)
            setattr(form, field, form_update[field])
            logging.info("Campo '%s' atualizado. Antigo: %s | Novo: %s", field, old_value, form_update[field])

    # Atualizar o schema completo (fields, layout, theme) dentro de form_schema
    old_schema = getattr(form, 'form_schema', None)
    setattr(form, 'form_schema', serialize_form_schema(form_update))
    logging.info("Schema atualizado. Antigo: %s | Novo: %s", old_schema, form_update)

    form.updated_at = datetime.utcnow()
    logging.info("updated_at definido para: %s", form.updated_at)

    db.add(form)
    await db.commit()
    await db.refresh(form)

    logging.info("Formulário atualizado com sucesso: %s", form.id)
    return form



# ------------------------
# Workflow CRUD
# ------------------------
async def create_workflow(db: AsyncSession, workflow_in: WorkflowCreate) -> Workflow:
    workflow = Workflow(
        id=str(uuid.uuid4()),
        name=workflow_in.name,
        description=workflow_in.description,
        ticket_id=workflow_in.form_id,
        extra_data=workflow_in.extra_data or {},
        is_active=workflow_in.is_active,
        created_by=workflow_in.created_by,
    )
    db.add(workflow)
    await db.commit()
    await db.refresh(workflow)
    return workflow

async def get_workflow(db: AsyncSession, workflow_id: str) -> Optional[Workflow]:
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    return result.scalars().first()

async def get_workflow_by_form(db: AsyncSession, ticket_id: str) -> Optional[Workflow]:
    result = await db.execute(select(Workflow).where(Workflow.ticket_id == ticket_id))
    return result.scalars().first()

async def get_workflows(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Workflow]:
    result = await db.execute(select(Workflow).offset(skip).limit(limit))
    return result.scalars().all()

async def update_workflow(db: AsyncSession, workflow_id: str, workflow_in: WorkflowUpdate) -> Optional[Workflow]:
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    workflow = result.scalars().first()
    if not workflow:
        return None
    for field, value in workflow_in.dict(exclude_unset=True).items():
        setattr(workflow, field, value)
    await db.commit()
    await db.refresh(workflow)
    return workflow

async def delete_workflow(db: AsyncSession, workflow_id: str) -> bool:
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    workflow = result.scalars().first()
    if not workflow:
        return False
    await db.delete(workflow)
    await db.commit()
    return True

# ------------------------
# WorkflowStep CRUD
# ------------------------
async def create_step(db: AsyncSession, step_in: WorkflowStepCreate, workflow_id: str) -> WorkflowStep:
    print(step_in)
    step = WorkflowStep(
        id=str(uuid.uuid4()),
        workflow_id=workflow_id,
        step_number=step_in.step_number,
        name=step_in.name,
        action_type=step_in.action_type or "manual",
        required_role=step_in.required_role,
        timeout_hours=step_in.timeout_hours,
        extra_data=step_in.extra_data or {},
    )
    db.add(step)
    await db.commit()
    await db.refresh(step)
    return step

async def get_step(db: AsyncSession, step_id: str) -> Optional[WorkflowStep]:
    result = await db.execute(select(WorkflowStep).where(WorkflowStep.id == step_id))
    return result.scalars().first()

async def get_steps(db: AsyncSession, workflow_id: str) -> List[WorkflowStep]:
    result = await db.execute(
        select(WorkflowStep)
        .where(WorkflowStep.workflow_id == workflow_id)
        .order_by(WorkflowStep.step_number)
    )
    return result.scalars().all()

async def update_step(db: AsyncSession, step_id: str, step_in: WorkflowStepUpdate) -> Optional[WorkflowStep]:
    result = await db.execute(select(WorkflowStep).where(WorkflowStep.id == step_id))
    step = result.scalars().first()
    if not step:
        return None
    for field, value in step_in.dict(exclude_unset=True).items():
        setattr(step, field, value)
    await db.commit()
    await db.refresh(step)
    return step

async def delete_step(db: AsyncSession, step_id: str) -> bool:
    result = await db.execute(select(WorkflowStep).where(WorkflowStep.id == step_id))
    step = result.scalars().first()
    if not step:
        return False
    await db.delete(step)
    await db.commit()
    return True

async def create_ticket_attachment(db: AsyncSession, attachment: TicketAttachment) -> TicketAttachment:
    """
    Cria um registro de attachment
    """
    db.add(attachment)
    await db.commit()
    await db.refresh(attachment)
    return attachment

async def get_ticket_attachment(db: AsyncSession, attachment_id: uuid.UUID) -> Optional[TicketAttachment]:
    result = await db.execute(
        select(TicketAttachment).where(TicketAttachment.id == attachment_id)
    )
    return result.scalars().first()

async def get_attachments_by_ticket(db: AsyncSession, ticket_id: uuid.UUID) -> List[TicketAttachment]:
    result = await db.execute(
        select(TicketAttachment).where(TicketAttachment.ticket_id == ticket_id)
    )
    return result.scalars().all()

async def delete_ticket_attachment(db: AsyncSession, attachment_id: uuid.UUID) -> bool:
    result = await db.execute(
        select(TicketAttachment).where(TicketAttachment.id == attachment_id)
    )
    attachment = result.scalars().first()
    if not attachment:
        return False
    await db.delete(attachment)
    await db.commit()
    return True