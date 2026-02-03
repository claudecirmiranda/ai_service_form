-- Extensões necessárias
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
-- Inclui o schema completo aqui
-- (O conteúdo do schema seria inserido aqui)
-- Database Schema para Sistema de Chamados com BPMN
-- Criado para PostgreSQL

-- =============================================
-- TABELAS DE CONFIGURAÇÃO E USUÁRIOS
-- =============================================

-- Tabela de usuários
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'user', -- admin, manager, user
    department VARCHAR(100),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de categorias de chamados
CREATE TABLE ticket_categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    sla_hours INTEGER DEFAULT 24,
    approval_levels INTEGER DEFAULT 1, -- número de níveis de aprovação
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =============================================
-- TABELAS DE PROCESSOS BPMN
-- =============================================

-- Definições de processos BPMN
CREATE TABLE bpmn_processes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    bpmn_xml TEXT NOT NULL, -- XML do processo BPMN
    version INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT true,
    category_id UUID REFERENCES ticket_categories(id),
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Elementos do processo (para controle granular)
CREATE TABLE bpmn_elements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    process_id UUID REFERENCES bpmn_processes(id) ON DELETE CASCADE,
    element_id VARCHAR(100) NOT NULL, -- ID do elemento no BPMN
    element_type VARCHAR(50) NOT NULL, -- startEvent, userTask, gateway, etc
    element_name VARCHAR(255),
    properties JSONB, -- propriedades específicas do elemento
    position_x INTEGER,
    position_y INTEGER
);

-- =============================================
-- TABELAS DE FORMULÁRIOS
-- =============================================

-- Definições de formulários
CREATE TABLE forms (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    form_schema JSONB NOT NULL, -- Schema do formulário em JSON
    version INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT true,
    category_id UUID REFERENCES ticket_categories(id),
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Campos do formulário (para indexação e busca)
CREATE TABLE form_fields (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    form_id UUID REFERENCES forms(id) ON DELETE CASCADE,
    field_name VARCHAR(100) NOT NULL,
    field_type VARCHAR(50) NOT NULL, -- text, number, select, date, file, etc
    field_label VARCHAR(255),
    is_required BOOLEAN DEFAULT false,
    validation_rules JSONB,
    field_order INTEGER,
    properties JSONB -- propriedades específicas do campo
);

-- =============================================
-- TABELAS DE CHAMADOS E EXECUÇÃO
-- =============================================

-- Chamados/tickets
CREATE TABLE tickets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ticket_number VARCHAR(20) UNIQUE NOT NULL, -- número sequencial amigável
    title VARCHAR(255) NOT NULL,
    description TEXT,
    category_id UUID REFERENCES ticket_categories(id),
    priority VARCHAR(20) DEFAULT 'medium', -- low, medium, high, critical
    status VARCHAR(50) DEFAULT 'open', -- open, in_progress, pending_approval, approved, rejected, closed
    requester_id UUID REFERENCES users(id),
    assigned_to UUID REFERENCES users(id),
    form_id UUID REFERENCES forms(id),
    form_data JSONB, -- dados preenchidos no formulário
    process_id UUID REFERENCES bpmn_processes(id),
    process_instance_id UUID, -- ID da instância do processo em execução
    sla_due_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    closed_at TIMESTAMP
);

-- Histórico de ações nos chamados
CREATE TABLE ticket_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ticket_id UUID REFERENCES tickets(id) ON DELETE CASCADE,
    action VARCHAR(100) NOT NULL, -- created, assigned, approved, rejected, etc
    performed_by UUID REFERENCES users(id),
    previous_status VARCHAR(50),
    new_status VARCHAR(50),
    comments TEXT,
    metadata JSONB, -- dados adicionais da ação
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE ticket_attachments (
    -- Primary Key
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Foreign Keys
    ticket_id UUID NOT NULL,
    uploaded_by UUID NOT NULL,
    
    -- File Metadata
    original_filename VARCHAR(255) NOT NULL,
    stored_filename VARCHAR(255) NOT NULL UNIQUE,
    file_path VARCHAR(512) NOT NULL,
    file_size INTEGER NOT NULL,
    mime_type VARCHAR(127) NOT NULL,
    file_extension VARCHAR(10),
    
    -- Storage Info
    storage_type VARCHAR(20) NOT NULL DEFAULT 'minio',
    storage_bucket VARCHAR(127),
    storage_url VARCHAR(512),
    
    -- Security & Validation
    checksum_md5 VARCHAR(32),
    is_virus_scanned BOOLEAN DEFAULT FALSE,
    scan_result VARCHAR(50),
    
    -- Status
    is_deleted BOOLEAN DEFAULT FALSE,
    deleted_at TIMESTAMP,
    deleted_by UUID,
    
    -- Metadata adicional
    description TEXT,
    form_field_name VARCHAR(100),
    
    -- Timestamps
    created_at TIMESTAMP NOT NULL DEFAULT (NOW() AT TIME ZONE 'UTC'),
    updated_at TIMESTAMP NOT NULL DEFAULT (NOW() AT TIME ZONE 'UTC'),
    
    -- Constraints
    CONSTRAINT fk_ticket FOREIGN KEY (ticket_id) REFERENCES tickets(id) ON DELETE CASCADE,
    CONSTRAINT fk_uploaded_by FOREIGN KEY (uploaded_by) REFERENCES users(id),
    CONSTRAINT fk_deleted_by FOREIGN KEY (deleted_by) REFERENCES users(id)
);

-- Índices
CREATE INDEX idx_ticket_attachments_ticket_id ON ticket_attachments(ticket_id);

-- =============================================
-- TABELAS DE APROVAÇÕES
-- =============================================

-- Níveis de aprovação por categoria
CREATE TABLE approval_levels (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    category_id UUID REFERENCES ticket_categories(id),
    level_number INTEGER NOT NULL, -- 1, 2, 3...
    level_name VARCHAR(100) NOT NULL, -- Supervisor, Gerente, Diretor
    required_role VARCHAR(50), -- role mínimo necessário
    auto_approve_conditions JSONB, -- condições para aprovação automática
    timeout_hours INTEGER DEFAULT 48,
    is_active BOOLEAN DEFAULT true
);

-- Aprovadores por nível
CREATE TABLE level_approvers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    level_id UUID REFERENCES approval_levels(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id),
    is_backup BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true
);

-- Aprovações específicas por chamado
CREATE TABLE ticket_approvals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ticket_id UUID REFERENCES tickets(id) ON DELETE CASCADE,
    level_id UUID REFERENCES approval_levels(id),
    approver_id UUID REFERENCES users(id),
    status VARCHAR(20) DEFAULT 'pending', -- pending, approved, rejected, timeout
    decision_date TIMESTAMP,
    comments TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =============================================
-- TABELAS DE EXECUÇÃO DE PROCESSOS
-- =============================================

-- Instâncias de processo em execução
CREATE TABLE process_instances (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    process_id UUID REFERENCES bpmn_processes(id),
    ticket_id UUID REFERENCES tickets(id),
    current_element_id VARCHAR(100), -- elemento atual do BPMN
    status VARCHAR(50) DEFAULT 'running', -- running, completed, failed, suspended
    variables JSONB, -- variáveis do processo
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- Tarefas ativas do processo
CREATE TABLE process_tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    instance_id UUID REFERENCES process_instances(id) ON DELETE CASCADE,
    element_id VARCHAR(100) NOT NULL, -- ID do elemento BPMN
    task_type VARCHAR(50) NOT NULL, -- userTask, serviceTask
    assigned_to UUID REFERENCES users(id),
    status VARCHAR(20) DEFAULT 'active', -- active, completed, failed
    due_date TIMESTAMP,
    task_data JSONB, -- dados específicos da tarefa
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- =============================================
-- TABELAS DE LOG E AUDITORIA
-- =============================================

-- Log de ações dos agentes de IA
CREATE TABLE ai_agent_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_type VARCHAR(50) NOT NULL, -- process-designer, form-builder, orchestrator
    action VARCHAR(100) NOT NULL,
    input_data JSONB,
    output_data JSONB,
    execution_time_ms INTEGER,
    success BOOLEAN DEFAULT true,
    error_message TEXT,
    user_id UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Auditoria geral do sistema
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    table_name VARCHAR(100) NOT NULL,
    record_id UUID NOT NULL,
    action VARCHAR(20) NOT NULL, -- INSERT, UPDATE, DELETE
    old_values JSONB,
    new_values JSONB,
    changed_by UUID REFERENCES users(id),
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =============================================
-- ÍNDICES PARA PERFORMANCE
-- =============================================

-- Índices principais
CREATE INDEX idx_tickets_status ON tickets(status);
CREATE INDEX idx_tickets_category ON tickets(category_id);
CREATE INDEX idx_tickets_requester ON tickets(requester_id);
CREATE INDEX idx_tickets_created_at ON tickets(created_at);
CREATE INDEX idx_tickets_sla_due ON tickets(sla_due_date);

CREATE INDEX idx_ticket_history_ticket ON ticket_history(ticket_id);
CREATE INDEX idx_ticket_approvals_ticket ON ticket_approvals(ticket_id);
CREATE INDEX idx_ticket_approvals_status ON ticket_approvals(status);

CREATE INDEX idx_process_instances_status ON process_instances(status);
CREATE INDEX idx_process_tasks_assigned ON process_tasks(assigned_to);
CREATE INDEX idx_process_tasks_status ON process_tasks(status);

CREATE INDEX idx_ai_agent_logs_type ON ai_agent_logs(agent_type);
CREATE INDEX idx_ai_agent_logs_created ON ai_agent_logs(created_at);

-- =============================================
-- VIEWS ÚTEIS
-- =============================================

-- View para dashboard de chamados
CREATE VIEW dashboard_tickets AS
SELECT 
    t.id,
    t.ticket_number,
    t.title,
    t.status,
    t.priority,
    tc.name as category_name,
    u_req.full_name as requester_name,
    u_ass.full_name as assigned_name,
    t.created_at,
    t.sla_due_date,
    CASE 
        WHEN t.sla_due_date < NOW() AND t.status NOT IN ('closed', 'approved') 
        THEN 'overdue'
        WHEN t.sla_due_date < NOW() + INTERVAL '2 hours' AND t.status NOT IN ('closed', 'approved')
        THEN 'warning'
        ELSE 'on_time'
    END as sla_status
FROM tickets t
LEFT JOIN ticket_categories tc ON t.category_id = tc.id
LEFT JOIN users u_req ON t.requester_id = u_req.id
LEFT JOIN users u_ass ON t.assigned_to = u_ass.id;

-- View para aprovações pendentes
CREATE VIEW pending_approvals AS
SELECT 
    ta.id,
    t.ticket_number,
    t.title,
    al.level_name,
    al.level_number,
    u.full_name as approver_name,
    ta.created_at,
    ta.created_at + INTERVAL '1 hour' * al.timeout_hours as timeout_date
FROM ticket_approvals ta
JOIN tickets t ON ta.ticket_id = t.id
JOIN approval_levels al ON ta.level_id = al.id
JOIN users u ON ta.approver_id = u.id
WHERE ta.status = 'pending';

-- =============================================
-- FUNÇÕES AUXILIARES
-- =============================================

-- Função para gerar número sequencial de ticket
CREATE OR REPLACE FUNCTION generate_ticket_number()
RETURNS VARCHAR(20) AS $$
DECLARE
    next_number INTEGER;
    formatted_number VARCHAR(20);
BEGIN
    -- Busca o próximo número sequencial
    SELECT COALESCE(MAX(CAST(SUBSTRING(ticket_number FROM 5) AS INTEGER)), 0) + 1 
    INTO next_number
    FROM tickets 
    WHERE ticket_number LIKE 'TK-%';
    
    -- Formata como TK-000001
    formatted_number := 'TK-' || LPAD(next_number::TEXT, 6, '0');
    
    RETURN formatted_number;
END;
$$ LANGUAGE plpgsql;

-- Trigger para auto-gerar número do ticket
CREATE OR REPLACE FUNCTION set_ticket_number()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.ticket_number IS NULL THEN
        NEW.ticket_number := generate_ticket_number();
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_set_ticket_number
    BEFORE INSERT ON tickets
    FOR EACH ROW
    EXECUTE FUNCTION set_ticket_number();

-- =============================================
-- DADOS INICIAIS
-- =============================================

-- Usuário admin padrão
INSERT INTO users (email, password_hash, full_name, role, department) VALUES
('admin@empresa.com', '$2b$12$example_hash', 'Administrador Sistema', 'admin', 'TI'),
('supervisor@empresa.com', '$2b$12$example_hash', 'Supervisor TI', 'manager', 'TI'),
('usuario@empresa.com', '$2b$12$example_hash', 'Usuário Teste', 'user', 'Operacional');

-- Categorias padrão
INSERT INTO ticket_categories (name, description, sla_hours, approval_levels) VALUES
('Suporte Técnico', 'Problemas técnicos e suporte geral', 24, 1),
('Solicitação de Acesso', 'Requests de acesso a sistemas', 48, 2),
('Compras', 'Solicitações de compra e procurement', 72, 3),
('RH', 'Solicitações de recursos humanos', 48, 2);

-- Níveis de aprovação padrão
INSERT INTO approval_levels (category_id, level_number, level_name, required_role, timeout_hours) 
SELECT 
    tc.id,
    1,
    'Supervisor',
    'manager',
    24
FROM ticket_categories tc
WHERE tc.name IN ('Suporte Técnico', 'Solicitação de Acesso', 'RH');

INSERT INTO approval_levels (category_id, level_number, level_name, required_role, timeout_hours)
SELECT 
    tc.id,
    2,
    'Gerente',
    'manager',
    48
FROM ticket_categories tc
WHERE tc.name IN ('Solicitação de Acesso', 'RH');

INSERT INTO approval_levels (category_id, level_number, level_name, required_role, timeout_hours)
SELECT 
    tc.id,
    1,
    'Supervisor',
    'manager',
    24
FROM ticket_categories tc
WHERE tc.name = 'Compras'
UNION ALL
SELECT 
    tc.id,
    2,
    'Gerente',
    'manager',
    48
FROM ticket_categories tc
WHERE tc.name = 'Compras'
UNION ALL
SELECT 
    tc.id,
    3,
    'Diretor',
    'admin',
    72
FROM ticket_categories tc
WHERE tc.name = 'Compras';

