// src/services/api.ts
import axios from "axios";
import { FormDefinition } from "../types/form";

// --- Configuração das bases de API ---
const backendAPI = axios.create({
  baseURL: "http://192.168.1.10:8003",
});

const formBuilderAPI = axios.create({
  baseURL: "http://192.168.1.10:8002",
});

// --- Tipos auxiliares ---
interface ExecuteTaskRequest {
  sections: Record<string, string>;   // prompts separados por seção
  context?: Record<string, any>;      // category, department, type, etc
}

interface ExecuteTaskResponse {
  success: boolean;
  form_schema: FormDefinition;
  metadata?: {
    sections_processed?: string[];
  };
}

interface WorkflowStep {
  step_number: number;
  name: string;
  action_type: string;
  required_role?: string | null;
  timeout_hours?: number | null;
  extra_data?: Record<string, any>;
  id: string;
  workflow_id: string;
}

interface WorkflowWithSteps {
  id: string;
  name: string;
  description?: string;
  form_id: string;
  extra_data?: Record<string, any>;
  is_active: boolean;
  created_by?: string | null;
  created_at: string;
  steps: WorkflowStep[];
}

// --- Backend API (porta 8003) ---
export async function getForms(): Promise<FormDefinition[]> {
  try {
    console.log("[api] GET /forms - iniciando requisição");
    const response = await backendAPI.get<FormDefinition[]>("/forms");
    console.log("[api] GET /forms - resposta recebida:", response.data);
    return response.data;
  } catch (err) {
    console.error("[api] GET /forms - erro:", err);
    throw err;
  }
}

export async function createForm(form: FormDefinition): Promise<FormDefinition> {
  const response = await backendAPI.post<FormDefinition>("/forms/from-agent", form);
  return response.data;
}

export async function updateForm(id: string, form: FormDefinition): Promise<FormDefinition> {
  const response = await backendAPI.put<FormDefinition>(`/forms/${id}`, form);
  return response.data;
}

// --- FormBuilder API (porta 8002) ---
export async function executeTask(request: ExecuteTaskRequest): Promise<ExecuteTaskResponse> {
  const response = await formBuilderAPI.post<ExecuteTaskResponse>("/execute", request);
  return response.data;
}

export async function getPreview(form: FormDefinition): Promise<any> {
  const response = await formBuilderAPI.post("/preview", form);
  return response.data;
}

export async function formBuilder(request: ExecuteTaskRequest): Promise<ExecuteTaskResponse> {
  const response = await formBuilderAPI.post<ExecuteTaskResponse>("/createform", request);
  return response.data;
}

interface PromptFormBuilderRequest {
  prompt: string;
}

type PromptFormBuilderResponse = Record<string, any>;

export async function promptFormBuilder(
  request: PromptFormBuilderRequest
): Promise<PromptFormBuilderResponse> {
  const response = await formBuilderAPI.post<PromptFormBuilderResponse>(
    "/gerar-formulario",
    request
  );

  return response.data;
}

// --- Extras (se precisar no front) ---
export async function getHealth() {
  const response = await formBuilderAPI.get("/health");
  return response.data;
}

export async function getCapabilities() {
  const response = await formBuilderAPI.get("/capabilities");
  return response.data;
}

export async function getTemplates() {
  const response = await formBuilderAPI.get("/templates");
  return response.data;
}

export async function getFormSchema(id: string) {
  const response = await backendAPI.get(`/forms/${id}/schema`);
  return response.data;
}

// Criar ticket
export async function createTicket(ticketData: {
  title: string;
  description?: string;
  category_id: string;
  requester_id: string;
  form_id: string;
  priority?: string;
  status?: string;
}) {
  const response = await backendAPI.post("/tickets/", ticketData);
  return response.data; // { id, ticket_number, ... }
}

// Enviar formulário para o Ticket
export async function submitTicket(ticketId: string, data: Record<string, any>) {
  try {
    const response = await backendAPI.post(`/tickets/${ticketId}/submit-form`, data, {
      headers: {
        "Content-Type": "application/json",
      },
    });
    return response.data;
  } catch (err: any) {
    console.error("Erro ao submeter ticket:", err.response?.data || err.message);
    throw new Error(
      `Erro ao submeter ticket: ${err.response?.status} ${JSON.stringify(err.response?.data)}`
    );
  }
}

// --- Opcional: submitTicket completo (com arquivos) ---
export async function submitTicket_completo(formId: string, data: Record<string, any>) {
  const hasFile = Object.values(data).some(
    (v) =>
      v instanceof File ||
      (Array.isArray(v) && v.some((item) => item instanceof File))
  );

  if (hasFile) {
    const formData = new FormData();
    for (const [key, value] of Object.entries(data)) {
      if (Array.isArray(value)) {
        value.forEach((item) => {
          if (item instanceof File) formData.append(key, item);
          else formData.append(key, String(item));
        });
      } else {
        if (value instanceof File) formData.append(key, value);
        else if (typeof value === "object") formData.append(key, JSON.stringify(value));
        else formData.append(key, String(value));
      }
    }
    const response = await backendAPI.post(`/tickets/${formId}/submit-form`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return response.data;
  } else {
    const response = await backendAPI.post(`/tickets/${formId}/submit-form`, data, {
      headers: { "Content-Type": "application/json" },
    });
    return response.data;
  }
}

// Buscar todos os tickets
export async function getTicket() {
  try {
    const response = await backendAPI.get(`/tickets`);
    return response.data;
  } catch (err: any) {
    console.error("Erro ao buscar tickets:", err.response?.data || err.message);
    throw new Error(`Erro ao buscar tickets: ${err.response?.status} ${JSON.stringify(err.response?.data)}`);
  }
}

// Buscar ticket por ID
export async function getTicketById(ticketId: string) {
  try {
    const response = await backendAPI.get(`/tickets/${ticketId}`);
    return response.data; // { ticket_id, ticket_number, title, form_id, form_data, ... }
  } catch (err: any) {
    console.error("Erro ao buscar ticket:", err.response?.data || err.message);
    throw new Error(`Erro ao buscar ticket: ${err.response?.status} ${JSON.stringify(err.response?.data)}`);
  }
}

// --- Função para progressão de ticket ---
export async function progressTicket(ticketId: string, data: { action: string; performed_by: string; comments?: string }) {
  const response = await backendAPI.post(`/tickets/${ticketId}/progress`, data, {
    headers: { "Content-Type": "application/json" },
  });
  return response.data;
}

// Buscar progressões/histórico de um ticket
export async function getTicketProgressions(ticketId: string) {
  try {
    const response = await backendAPI.get(`/tickets/${ticketId}/progressions`);
    return response.data; // deve retornar Array<{action, previous_status, new_status, comments, created_at, performed_by}>
  } catch (err: any) {
    console.error("Erro ao buscar progressões do ticket:", err.response?.data || err.message);
    throw new Error(
      `Erro ao buscar progressões do ticket: ${err.response?.status} ${JSON.stringify(err.response?.data)}`
    );
  }
}

// Workflow CRUD
export const createWorkflow = async (workflowData: any) => {
  const { data } = await backendAPI.post("/workflows", workflowData);
  return data;
};

export const getWorkflows = async () => {
  const { data } = await backendAPI.get("/workflows");
  return data;
};

export const getWorkflowWithStepsByForm = async (form_id: string): Promise<WorkflowWithSteps> => {
  const { data } = await backendAPI.get(`/workflows/form/${form_id}`);
  return data;
};

export const getWorkflowById = async (workflowId: string) => {
  const { data } = await backendAPI.get(`/workflows/${workflowId}`);
  return data;
};

export const updateWorkflow = async (workflowId: string, workflowData: any) => {
  const { data } = await backendAPI.put(`/workflows/${workflowId}`, workflowData);
  return data;
};

export const deleteWorkflow = async (workflowId: string) => {
  const { data } = await backendAPI.delete(`/workflows/${workflowId}`);
  return data;
};


// =========================
// Workflow Step API
// =========================

// Criar um step dentro de um workflow
export const createWorkflowStep = async (workflowId: string, stepData: any) => {
  const { data } = await backendAPI.post(`/workflows/${workflowId}/steps`, stepData);
  return data;
};

// Listar steps de um workflow
export const getWorkflowSteps = async (workflowId: string) => {
  const { data } = await backendAPI.get(`/workflows/${workflowId}/steps`);
  return data;
};

// Obter um step específico
export const getWorkflowStep = async (stepId: string) => {
  const { data } = await backendAPI.get(`/workflows/steps/${stepId}`);
  return data;
};

// Atualizar step
export const updateWorkflowStep = async (stepId: string, stepData: any) => {
  const { data } = await backendAPI.put(`/workflows/steps/${stepId}`, stepData);
  return data;
};

// Deletar step
export const deleteWorkflowStep = async (stepId: string) => {
  const { data } = await backendAPI.delete(`/workflows/steps/${stepId}`);
  return data;
};

// Gerar o WorkFlow pelo Agent de IA
export const generateWorkflow = async (form_id: string) => {
  const response = await formBuilderAPI.get(`/generate_workflow/${form_id}`);
  return response.data;
};


// ------------------------
// Ticket Attachments API
// ------------------------

export interface TicketAttachment {
  id: string;
  ticket_id: string;
  file_path: string;
  mime_type: string;
  uploaded_by: string;
  form_field_name?: string;
  description?: string;
  created_at: string;
}

export interface TicketAttachmentList {
  attachments: TicketAttachment[];
}

// Listar attachments de um ticket
export async function getTicketAttachments(ticketId: string): Promise<TicketAttachment[]> {
  const response = await backendAPI.get<TicketAttachmentList>(`/tickets/${ticketId}/attachments`);
  return response.data.attachments;
}

// Upload de arquivo para ticket
export async function uploadTicketAttachment(
  ticketId: string,
  file: File,
  uploaded_by: string,
  form_field_name?: string,
  description?: string
): Promise<TicketAttachment> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("uploaded_by", uploaded_by);
  if (form_field_name) formData.append("form_field_name", form_field_name);
  if (description) formData.append("description", description);

  const response = await backendAPI.post<TicketAttachment>(
    `/tickets/${ticketId}/attachments`,
    formData,
    {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    }
  );
  return response.data;
}

// Download de arquivo
export async function downloadTicketAttachment(attachmentId: string): Promise<Blob> {
  const response = await backendAPI.get(`/attachments/${attachmentId}/download`, {
    responseType: "blob",
  });
  return response.data;
}

// Deletar attachment
export async function deleteTicketAttachment(attachmentId: string): Promise<void> {
  await backendAPI.delete(`/attachments/${attachmentId}`);
}