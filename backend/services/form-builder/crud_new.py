"""
CRUD operations para o serviço Form Builder
"""

import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.sql import func
from sqlalchemy.orm import selectinload

from models import Form, TicketCategory, Ticket
from schemas import FormSchema, FormCreate, FormRead

def serialize_form_schema(schema_dict):
    """
    Serializa o schema convertendo UUIDs em strings
    para compatibilidade com JSON
    """
    def convert_uuid(obj):
        if isinstance(obj, uuid.UUID):
            return str(obj)
        if isinstance(obj, dict):
            return {k: convert_uuid(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [convert_uuid(v) for v in obj]
        return obj
    return convert_uuid(schema_dict)

def deserialize_form_schema(schema_dict):
    """
    Deserializa o schema convertendo strings em UUIDs quando necessário
    """
    def convert_string_to_uuid(obj):
        if isinstance(obj, dict):
            return {k: convert_string_to_uuid(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [convert_string_to_uuid(v) for v in obj]
        # Tentativa de converter strings que parecem UUIDs
        if isinstance(obj, str):
            try:
                # Verifica se é um UUID válido
                uuid.UUID(obj)
                return obj  # Mantém como string para compatibilidade
            except ValueError:
                pass
        return obj
    return convert_string_to_uuid(schema_dict)

async def create_form_from_agent(db: AsyncSession, form_schema: FormSchema) -> Form:
    """
    Cria um formulário no banco a partir do schema gerado pelo agent
    """
    # Mapear categoria a partir do nome no metadata
    category_name = form_schema.metadata.get("category")
    category_id = None

    if category_name:
        # Buscar categoria pelo nome (case-insensitive)
        result = await db.execute(
            select(TicketCategory.id)
            .where(func.lower(TicketCategory.name) == category_name.lower())
        )
        category_row = result.scalar_one_or_none()
        if category_row:
            category_id = category_row

    # Garantir que temos um ID válido
    form_id = form_schema.id
    if not form_id:
        form_id = str(uuid.uuid4())
    elif isinstance(form_id, str):
        # Validar se é um UUID válido
        try:
            uuid.UUID(form_id)
        except ValueError:
            form_id = str(uuid.uuid4())

    # Criar registro na tabela forms
    db_form = Form(
        id=uuid.UUID(form_id),
        name=form_schema.name,
        description=form_schema.description,
        form_schema=serialize_form_schema(form_schema.dict()),  # Campo correto no modelo
        created_by=form_schema.created_by,
        category_id=category_id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    db.add(db_form)
    await db.commit()
    await db.refresh(db_form)
    return db_form

async def create_form(db: AsyncSession, form: FormCreate) -> Form:
    """
    Cria um formulário padrão no banco
    """
    db_form = Form(
        id=uuid.uuid4(),
        name=form.name,
        description=form.description,
        form_schema=serialize_form_schema(form.schema),
        created_by=form.created_by,
        category_id=form.category_id
    )
    
    db.add(db_form)
    await db.commit()
    await db.refresh(db_form)
    return db_form

async def get_forms(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Form]:
    """
    Lista todos os formulários com paginação
    """
    result = await db.execute(
        select(Form)
        .options(selectinload(Form.category))
        .offset(skip)
        .limit(limit)
        .order_by(Form.created_at.desc())
    )
    return result.scalars().all()

async def get_form_by_id(db: AsyncSession, form_id: uuid.UUID) -> Optional[Form]:
    """
    Busca um formulário pelo ID
    """
    result = await db.execute(
        select(Form)
        .options(selectinload(Form.category))
        .where(Form.id == form_id)
    )
    return result.scalar_one_or_none()

async def get_form_by_name(db: AsyncSession, name: str) -> Optional[Form]:
    """
    Busca um formulário pelo nome
    """
    result = await db.execute(
        select(Form)
        .where(Form.name == name)
    )
    return result.scalar_one_or_none()

async def update_form(db: AsyncSession, form_id: uuid.UUID, form_update: dict) -> Optional[Form]:
    """
    Atualiza um formulário existente
    """
    form = await get_form_by_id(db, form_id)
    if not form:
        return None
    
    # Atualizar campos permitidos
    for field, value in form_update.items():
        if hasattr(form, field) and field not in ['id', 'created_at']:
            if field == 'form_schema' and isinstance(value, dict):
                setattr(form, field, serialize_form_schema(value))
            else:
                setattr(form, field, value)
    
    form.updated_at = datetime.utcnow()
    
    db.add(form)
    await db.commit()
    await db.refresh(form)
    return form

async def delete_form(db: AsyncSession, form_id: uuid.UUID) -> bool:
    """
    Remove um formulário do banco
    """
    form = await get_form_by_id(db, form_id)
    if not form:
        return False
    
    await db.delete(form)
    await db.commit()
    return True

async def get_forms_by_category(db: AsyncSession, category_id: uuid.UUID) -> List[Form]:
    """
    Lista formulários por categoria
    """
    result = await db.execute(
        select(Form)
        .options(selectinload(Form.category))
        .where(Form.category_id == category_id)
        .order_by(Form.created_at.desc())
    )
    return result.scalars().all()

async def search_forms(db: AsyncSession, query: str, skip: int = 0, limit: int = 50) -> List[Form]:
    """
    Busca formulários por nome ou descrição
    """
    search_pattern = f"%{query}%"
    result = await db.execute(
        select(Form)
        .options(selectinload(Form.category))
        .where(
            (Form.name.ilike(search_pattern)) |
            (Form.description.ilike(search_pattern))
        )
        .offset(skip)
        .limit(limit)
        .order_by(Form.created_at.desc())
    )
    return result.scalars().all()

async def get_form_statistics(db: AsyncSession) -> dict:
    """
    Retorna estatísticas dos formulários
    """
    # Total de formulários
    total_forms = await db.execute(select(func.count(Form.id)))
    total_count = total_forms.scalar()
    
    # Formulários por categoria
    category_stats = await db.execute(
        select(TicketCategory.name, func.count(Form.id))
        .outerjoin(Form, TicketCategory.id == Form.category_id)
        .group_by(TicketCategory.id, TicketCategory.name)
    )
    
    # Formulários criados recentemente (última semana)
    from datetime import timedelta
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_forms = await db.execute(
        select(func.count(Form.id))
        .where(Form.created_at >= week_ago)
    )
    recent_count = recent_forms.scalar()
    
    return {
        "total_forms": total_count,
        "recent_forms": recent_count,
        "forms_by_category": [
            {"category": name, "count": count}
            for name, count in category_stats.all()
        ]
    }

# =============================================
# OPERAÇÕES DE VALIDAÇÃO
# =============================================

async def validate_form_submission(db: AsyncSession, form_id: uuid.UUID, submission: dict) -> dict:
    """
    Valida uma submissão de formulário contra seu schema
    """
    form = await get_form_by_id(db, form_id)
    if not form:
        return {"valid": False, "errors": [{"message": "Formulário não encontrado"}]}
    
    schema = form.form_schema
    fields = schema.get("fields", [])
    errors = []
    warnings = []
    
    # Validar cada campo
    for field in fields:
        field_id = field.get("id") or field.get("name")
        field_name = field.get("name", field_id)
        field_label = field.get("label", field_name)
        field_type = field.get("type", "text")
        validations = field.get("validations", [])
        value = submission.get(field_name)
        
        # Aplicar validações
        for rule in validations:
            rule_type = rule.get("type")
            rule_value = rule.get("value")
            rule_message = rule.get("message", f"Erro de validação em {field_label}")
            
            if rule_type == "required":
                if value is None or value == "" or (isinstance(value, list) and len(value) == 0):
                    errors.append({
                        "field": field_name,
                        "field_label": field_label,
                        "message": rule_message,
                        "type": "required"
                    })
            
            elif rule_type == "minLength" and value is not None:
                if len(str(value)) < rule_value:
                    errors.append({
                        "field": field_name,
                        "field_label": field_label,
                        "message": rule_message,
                        "type": "minLength"
                    })
            
            elif rule_type == "maxLength" and value is not None:
                if len(str(value)) > rule_value:
                    errors.append({
                        "field": field_name,
                        "field_label": field_label,
                        "message": rule_message,
                        "type": "maxLength"
                    })
            
            elif rule_type == "min" and value is not None:
                try:
                    if float(value) < rule_value:
                        errors.append({
                            "field": field_name,
                            "field_label": field_label,
                            "message": rule_message,
                            "type": "min"
                        })
                except (ValueError, TypeError):
                    warnings.append({
                        "field": field_name,
                        "message": f"Valor não numérico em campo numérico: {field_label}"
                    })
            
            elif rule_type == "max" and value is not None:
                try:
                    if float(value) > rule_value:
                        errors.append({
                            "field": field_name,
                            "field_label": field_label,
                            "message": rule_message,
                            "type": "max"
                        })
                except (ValueError, TypeError):
                    warnings.append({
                        "field": field_name,
                        "message": f"Valor não numérico em campo numérico: {field_label}"
                    })
            
            elif rule_type == "pattern" and value is not None:
                import re
                if not re.match(rule_value, str(value)):
                    errors.append({
                        "field": field_name,
                        "field_label": field_label,
                        "message": rule_message,
                        "type": "pattern"
                    })
        
        # Validações específicas por tipo de campo
        if field_type == "email" and value:
            import re
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
            if not re.match(email_pattern, str(value)):
                errors.append({
                    "field": field_name,
                    "field_label": field_label,
                    "message": "E-mail inválido",
                    "type": "email"
                })
        
        elif field_type == "url" and value:
            import re
            url_pattern = r'^https?://.+'
            if not re.match(url_pattern, str(value)):
                errors.append({
                    "field": field_name,
                    "field_label": field_label,
                    "message": "URL inválida",
                    "type": "url"
                })
    
    # Verificar campos extras na submissão
    schema_field_names = {field.get("name") or field.get("id") for field in fields}
    extra_fields = set(submission.keys()) - schema_field_names
    if extra_fields:
        warnings.append({
            "message": f"Campos extras encontrados: {', '.join(extra_fields)}"
        })
    
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "validated_fields": len(fields),
        "submitted_fields": len(submission)
    }

# =============================================
# OPERAÇÕES DE TICKETS
# =============================================

async def associate_form_with_ticket(db: AsyncSession, ticket_id: uuid.UUID, form_id: uuid.UUID) -> bool:
    """
    Associa um formulário a um ticket
    """
    try:
        ticket = await db.get(Ticket, ticket_id)
        form = await db.get(Form, form_id)
        
        if not ticket or not form:
            return False
        
        ticket.form_id = form_id
        ticket.updated_at = datetime.utcnow()
        
        db.add(ticket)
        await db.commit()
        return True
    except Exception:
        return False

async def submit_form_to_ticket(db: AsyncSession, ticket_id: uuid.UUID, form_data: dict) -> dict:
    """
    Submete dados de formulário para um ticket
    """
    # Buscar ticket
    ticket = await db.get(Ticket, ticket_id)
    if not ticket:
        return {"success": False, "error": "Ticket não encontrado"}
    
    # Verificar se tem formulário associado
    if not ticket.form_id:
        return {"success": False, "error": "Ticket não possui formulário associado"}
    
    # Validar dados contra o schema
    validation_result = await validate_form_submission(db, ticket.form_id, form_data)
    
    if not validation_result["valid"]:
        return {
            "success": False,
            "error": "Dados inválidos",
            "validation_errors": validation_result["errors"]
        }
    
    # Salvar dados
    ticket.form_data = form_data
    ticket.updated_at = datetime.utcnow()
    
    # Pode atualizar status automaticamente se desejado
    if ticket.status == "pending_form":
        ticket.status = "form_submitted"
    
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)
    
    return {
        "success": True,
        "ticket_id": str(ticket.id),
        "ticket_number": ticket.ticket_number,
        "message": "Formulário submetido com sucesso",
        "validation_warnings": validation_result.get("warnings", [])
    }