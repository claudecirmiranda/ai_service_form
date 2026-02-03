import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, Integer, Table, ForeignKey, Text, DateTime, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
from sqlalchemy.dialects.postgresql import UUID as PG_UUID


# --- association tables ---
role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", PG_UUID(as_uuid=True), ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", PG_UUID(as_uuid=True), ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
)

user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", PG_UUID(as_uuid=True), ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
)


# ==============================================
# Usuários
# ==============================================
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="user", nullable=False)
    department = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relações
    tickets_requested = relationship("Ticket", back_populates="requester", foreign_keys="Ticket.requester_id")
    tickets_assigned = relationship("Ticket", back_populates="assignee", foreign_keys="Ticket.assigned_to")
    forms_created = relationship("Form", back_populates="creator")
    bpmn_processes_created = relationship("BPMNProcess", back_populates="creator")
    ai_logs = relationship("AIAgentLog", back_populates="user")

    # RBAC relationship - a user can have many roles
    roles = relationship("Role", secondary=user_roles, back_populates="users")

class Role(Base):
    __tablename__ = "roles"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(80), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    is_system = Column(Boolean, default=False)  # reserved roles
    created_at = Column(DateTime, server_default=func.now())

    permissions = relationship("Permission", secondary=role_permissions, back_populates="roles")
    users = relationship("User", secondary=user_roles, back_populates="roles")



class Permission(Base):
    __tablename__ = "permissions"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(120), unique=True, nullable=False)  # e.g. "users:create"
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    roles = relationship("Role", secondary=role_permissions, back_populates="permissions")
        
# ==============================================
# Categorias de tickets
# ==============================================
class TicketCategory(Base):
    __tablename__ = "ticket_categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    sla_hours = Column(Integer, default=24)
    approval_levels = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relações
    tickets = relationship("Ticket", back_populates="category")
    bpmn_processes = relationship("BPMNProcess", back_populates="category")

# ==============================================
# Formulários
# ==============================================
class Form(Base):
    __tablename__ = "forms"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    form_schema = Column(JSONB, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    category_id = Column(UUID(as_uuid=True), ForeignKey("ticket_categories.id"))

    # Relações
    tickets = relationship("Ticket", back_populates="form")
    creator = relationship("User", back_populates="forms_created")

class FormField(Base):
    __tablename__ = "form_fields"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    form_id = Column(UUID(as_uuid=True), ForeignKey("forms.id", ondelete="CASCADE"))
    field_name = Column(String(100), nullable=False)
    field_type = Column(String(50), nullable=False)
    field_label = Column(String(255))
    is_required = Column(Boolean, default=False)
    validation_rules = Column(JSONB)
    field_order = Column(Integer)
    properties = Column(JSONB)

# ==============================================
# Tickets
# ==============================================
class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_number = Column(String(20), unique=True, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    category_id = Column(UUID(as_uuid=True), ForeignKey("ticket_categories.id"), nullable=False)
    requester_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    assigned_to = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    form_id = Column(UUID(as_uuid=True), ForeignKey("forms.id"), nullable=False)
    form_data = Column(JSONB, nullable=True)
    process_id = Column(UUID(as_uuid=True), ForeignKey("bpmn_processes.id"), nullable=True)
    process_instance_id = Column(UUID(as_uuid=True), nullable=True)

    status = Column(String(50), default="open")
    priority = Column(String(20), default="medium")
    sla_due_date = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)

    # Relações
    form = relationship("Form", back_populates="tickets")
    category = relationship("TicketCategory", back_populates="tickets")
    requester = relationship("User", back_populates="tickets_requested", foreign_keys=[requester_id])
    assignee = relationship("User", back_populates="tickets_assigned", foreign_keys=[assigned_to])
    process = relationship("BPMNProcess", back_populates="tickets")
    history = relationship("TicketHistory", back_populates="ticket", cascade="all, delete-orphan")
    progressions = relationship(
        "TicketProgression",
        back_populates="ticket",
        cascade="all, delete-orphan",
        order_by="TicketProgression.created_at"
    )
    
    # Adicionar este relationship
    attachments = relationship(
        "TicketAttachment", 
        back_populates="ticket",
        cascade="all, delete-orphan",
        lazy="dynamic"  # Permite queries otimizadas
    )
    

# ==============================================
# Ticket Progression
# ==============================================
class TicketProgression(Base):
    __tablename__ = "ticket_progressions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id = Column(UUID(as_uuid=True), ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False)
    step_name = Column(String(150), nullable=False)
    action = Column(String(100), nullable=False)
    performed_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    previous_status = Column(String(50))
    new_status = Column(String(50))
    comments = Column(Text)
    extra_data = Column("metadata", JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)

    ticket = relationship("Ticket", back_populates="progressions")
    user = relationship("User")

    @property
    def meta(self):
        return self.extra_data

    @meta.setter
    def meta(self, value):
        self.extra_data = value

# ==============================================
# Ticket History
# ==============================================
class TicketHistory(Base):
    __tablename__ = "ticket_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id = Column(UUID(as_uuid=True), ForeignKey("tickets.id"))
    action = Column(String(100), nullable=False)
    performed_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    previous_status = Column(String(50))
    new_status = Column(String(50))
    comments = Column(Text)
    extra_data = Column("metadata", JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)

    ticket = relationship("Ticket", back_populates="history")
    user = relationship("User")

    @property
    def meta(self):
        return self.extra_data

    @meta.setter
    def meta(self, value):
        self.extra_data = value

# ==============================================
# BPMN Processes
# ==============================================
class BPMNProcess(Base):
    __tablename__ = "bpmn_processes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    bpmn_xml = Column(Text, nullable=False)
    version = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    category_id = Column(UUID(as_uuid=True), ForeignKey("ticket_categories.id"))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))

    tickets = relationship("Ticket", back_populates="process")
    category = relationship("TicketCategory", back_populates="bpmn_processes")
    creator = relationship("User", back_populates="bpmn_processes_created")

# ==============================================
# AI Agent Logs
# ==============================================
class AIAgentLog(Base):
    __tablename__ = "ai_agent_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_type = Column(String(50), nullable=False)
    action = Column(String(100), nullable=False)
    input_data = Column(JSONB)
    output_data = Column(JSONB)
    execution_time_ms = Column(Integer)
    success = Column(Boolean, default=True)
    error_message = Column(Text)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(TIMESTAMP, server_default=func.now())

    user = relationship("User", back_populates="ai_logs")

# ==============================================
# Workflows e Steps
# ==============================================
class Workflow(Base):
    __tablename__ = "workflows"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id = Column(UUID(as_uuid=True), ForeignKey("tickets.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    extra_data = Column("metadata", JSONB)
    is_active = Column(Boolean, default=True)
    created_by = Column(UUID(as_uuid=True), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

class WorkflowStep(Base):
    __tablename__ = "workflow_steps"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workflow_id = Column(UUID(as_uuid=True), ForeignKey("workflows.id"), nullable=False)
    step_number = Column(Integer, nullable=False)
    name = Column(String(150), nullable=False)
    action_type = Column(String(30), default="manual")
    assigned_user_id = Column(UUID(as_uuid=True), nullable=True)
    assigned_role = Column(String(60), nullable=True)
    required_role = Column(String(60), nullable=True)
    timeout_hours = Column(Integer, nullable=True)
    extra_data = Column("metadata", JSONB)
    
class TicketAttachment(Base):
    """
    Modelo para armazenar metadados de arquivos anexados aos tickets.
    Os arquivos físicos são armazenados em storage externo (MinIO/OCI).
    """
    __tablename__ = "ticket_attachments"

    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Foreign Keys
    ticket_id = Column(UUID(as_uuid=True), ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # File Metadata
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False, unique=True)  # Nome único no storage
    file_path = Column(String(512), nullable=False)  # Caminho completo no storage
    file_size = Column(Integer, nullable=False)  # Tamanho em bytes
    mime_type = Column(String(127), nullable=False)
    file_extension = Column(String(10), nullable=True)
    
    # Storage Info
    storage_type = Column(String(20), nullable=False, default="minio")  # minio, oci, local
    storage_bucket = Column(String(127), nullable=True)  # Bucket/container name
    storage_url = Column(String(512), nullable=True)  # URL pública se disponível
    
    # Security & Validation
    checksum_md5 = Column(String(32), nullable=True)  # Para validação de integridade
    is_virus_scanned = Column(Boolean, default=False)
    scan_result = Column(String(50), nullable=True)  # clean, infected, not_scanned
    
    # Status
    is_deleted = Column(Boolean, default=False)  # Soft delete
    deleted_at = Column(DateTime, nullable=True)
    deleted_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Metadata adicional
    description = Column(Text, nullable=True)  # Descrição opcional do arquivo
    form_field_name = Column(String(100), nullable=True)  # Campo do formulário que originou o upload
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    ticket = relationship("Ticket", back_populates="attachments")
    uploader = relationship("User", foreign_keys=[uploaded_by])
    deleter = relationship("User", foreign_keys=[deleted_by])

    def __repr__(self):
        return f"<TicketAttachment(id={self.id}, filename={self.original_filename}, ticket_id={self.ticket_id})>"

    @property
    def file_size_mb(self):
        """Retorna o tamanho do arquivo em MB"""
        return round(self.file_size / (1024 * 1024), 2)

    @property
    def is_image(self):
        """Verifica se o arquivo é uma imagem"""
        image_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp', 'image/svg+xml']
        return self.mime_type in image_types

    @property
    def is_document(self):
        """Verifica se o arquivo é um documento"""
        doc_types = [
            'application/pdf',
            'application/msword',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'application/vnd.ms-excel',
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'text/plain',
            'text/csv'
        ]
        return self.mime_type in doc_types

    