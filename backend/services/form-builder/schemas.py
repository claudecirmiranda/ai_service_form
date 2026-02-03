# backend\services\form-builder\schemas.py
from pydantic import BaseModel, UUID4
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime

# ==============================================
# Formulários e campos
# ==============================================
class ValidationRule(BaseModel):
    type: str
    value: Optional[Any] = None
    message: Optional[str] = None

class FormFieldSchema(BaseModel):
    id: Optional[UUID]
    name: str
    label: str
    type: str
    placeholder: Optional[str] = None
    default_value: Optional[Any] = None
    options: Optional[List[Dict[str, Any]]] = None
    validations: Optional[List[ValidationRule]] = []
    properties: Optional[Dict[str, Any]] = {}
    conditional_logic: Optional[Dict[str, Any]] = None
    order: Optional[int] = None

class FormSchema(BaseModel):
    id: Optional[UUID]
    name: str
    description: Optional[str] = None
    fields: List[FormFieldSchema]
    layout: Optional[Dict[str, Any]] = {}
    theme: Optional[str] = "modern"
    metadata: Optional[Dict[str, Any]] = {}
    created_by: Optional[UUID]

class FormCreate(BaseModel):
    name: str
    description: Optional[str] = None
    form_schema: Dict[str, Any]
    category_id: Optional[UUID] = None
    created_by: Optional[UUID] = None

class FormRead(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    form_schema: Dict[str, Any]

    class Config:
        orm_mode = True

class FormSubmission(BaseModel):
    data: Dict[str, Any]

# ==============================================
# Tickets
# ==============================================
class TicketBase(BaseModel):
    title: str
    description: Optional[str] = None
    category_id: Optional[UUID] = None
    priority: Optional[str] = "medium"
    requester_id: Optional[UUID] = None
    assigned_to: Optional[UUID] = None
    form_id: Optional[UUID] = None
    form_data: Optional[Dict[str, Any]] = None

class TicketCreate(BaseModel):
    title: str
    description: str
    category_id: UUID
    requester_id: UUID
    form_id: Optional[UUID] = None
    priority: str = "medium"   # low | medium | high
    status: str = "open"       # open | in_progress | closed

class TicketUpdate(BaseModel):
    title: Optional[str]
    description: Optional[str]
    priority: Optional[str]
    status: Optional[str]
    assigned_to: Optional[UUID]
    form_data: Optional[Dict[str, Any]]

class TicketOut(TicketBase):
    id: UUID
    ticket_number: str
    status: str
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime]

    class Config:
        orm_mode = True

# --- Consulta de Tickets ---
class TicketListResponse(BaseModel):
    ticket_id: str
    ticket_number: str
    title: str
    status: str
    created_at: datetime

class TicketHistoryItem(BaseModel):
    id: str
    action: str
    performed_by: Optional[str] = None
    previous_status: Optional[str] = None
    new_status: Optional[str] = None
    comments: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime

class TicketDetailResponse(BaseModel):
    ticket_id: str
    ticket_number: str
    title: str
    description: Optional[str] = None
    status: str
    priority: Optional[str] = None
    category_id: Optional[str] = None
    form_id: Optional[UUID] = None
    form_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime] = None
    history: List[TicketHistoryItem] = []

# --- Progressão / Atualização de Ticket ---
class TicketProgressRequest(BaseModel):
    action: str
    performed_by: Optional[UUID] = None
    comments: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class TicketProgressResponse(BaseModel):
    success: bool
    ticket_id: str
    new_status: str
    message: str

# --- Encerramento de Ticket ---
class TicketCloseRequest(BaseModel):
    resolution: str
    closed_by: Optional[UUID] = None

class TicketCloseResponse(BaseModel):
    success: bool
    ticket_id: str
    ticket_number: str
    new_status: str
    message: str

# --- Ticket Progression ---
class TicketProgressCreate(BaseModel):
    action: str
    performed_by: Optional[UUID] = None
    comments: Optional[str] = None
    new_status: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class TicketProgressOut(BaseModel):
    id: UUID
    ticket_id: UUID
    step_name: Optional[str] = None
    action: str
    performed_by: Optional[UUID] = None
    previous_status: Optional[str] = None
    new_status: Optional[str] = None
    comments: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        orm_mode = True

# =========================
# Workflow Schemas
# =========================
class WorkflowBase(BaseModel):
    name: str
    description: Optional[str] = None
    form_id: UUID  # Padronizado para UUID
    extra_data: Optional[Dict] = None
    is_active: Optional[bool] = True
    created_by: Optional[UUID] = None  # melhor UUID, se for FK de User


class WorkflowCreate(WorkflowBase):
    pass


class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    form_id: Optional[UUID] = None  # corrigido para UUID + opcional
    description: Optional[str] = None
    extra_data: Optional[Dict] = None
    is_active: Optional[bool] = None


class WorkflowOut(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    form_id: UUID
    extra_data: Optional[Dict] = None
    is_active: bool
    created_by: Optional[UUID] = None
    created_at: datetime

    class Config:
        orm_mode = True


# =========================
# WorkflowStep Schemas
# =========================
class WorkflowStepBase(BaseModel):
    step_number: int
    name: str
    action_type: Optional[str] = "manual"
    required_role: Optional[str] = None
    timeout_hours: Optional[int] = None
    extra_data: Optional[Dict] = None


class WorkflowStepCreate(WorkflowStepBase):
    pass


class WorkflowStepUpdate(BaseModel):
    step_number: Optional[int] = None
    name: Optional[str] = None
    action_type: Optional[str] = None
    required_role: Optional[str] = None
    timeout_hours: Optional[int] = None
    extra_data: Optional[Dict] = None


class WorkflowStepOut(WorkflowStepBase):
    id: UUID
    workflow_id: UUID

    class Config:
        orm_mode = True

# =========================
# Schema Workflow com Steps
# =========================
class WorkflowWithStepsOut(WorkflowOut):
    steps: list[WorkflowStepOut] = []        
    
# --------------------------------
# Base Schema TicketAttachmentBase
# --------------------------------
class TicketAttachmentBase(BaseModel):
    ticket_id: UUID
    uploaded_by: UUID
    original_filename: str
    stored_filename: str
    file_path: str
    file_size: int
    mime_type: str
    file_extension: Optional[str] = None
    storage_type: str
    storage_bucket: Optional[str] = None
    storage_url: Optional[str] = None
    description: Optional[str] = None
    form_field_name: Optional[str] = None


# -------------------------
# Schema para criação
# -------------------------
class TicketAttachmentCreate(TicketAttachmentBase):
    pass  # Todos os campos obrigatórios devem ser enviados no upload


# -------------------------
# Schema para resposta / leitura
# -------------------------
class TicketAttachmentSchema(TicketAttachmentBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # substitui orm_mode no Pydantic V2


# -------------------------
# Schema para atualização parcial
# -------------------------
class TicketAttachmentUpdate(BaseModel):
    description: Optional[str] = None
    form_field_name: Optional[str] = None

    class Config:
        from_attributes = True


# -------------------------
# Schema para listagem
# -------------------------
class TicketAttachmentList(BaseModel):
    attachments: List[TicketAttachmentSchema]