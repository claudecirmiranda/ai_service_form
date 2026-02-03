// src/components/TestPipeline/TicketProgressionPanel.tsx
import { useEffect, useState } from "react";
import {
  getTicketById,
  getFormSchema,
  progressTicket,
  getTicket,
  getWorkflowWithStepsByForm,
} from "../../services/api";
import { FormDefinition } from "../../types/form";
import TicketForm from "../TicketForm/TicketForm";
import TicketFlow, { WorkflowStep } from "./TicketFlow";

import BPMNViewer from "./BPMNViewer";
import { bpmnXml } from "./mockBpmnXml";

interface Ticket {
  ticket_id: string;
  ticket_number: string;
  title: string;
  description?: string;
  status: string;
  priority: string;
  category_id: string;
  form_id: string;
  history: [];
  form_data: Record<string, any>;
}

interface Log {
  type: "success" | "error" | "info";
  message: string;
  timestamp: string;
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

export default function TicketProgressionPanel() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [selectedTicketId, setSelectedTicketId] = useState<string | null>(null);
  const [ticketData, setTicketData] = useState<Ticket | null>(null);
  const [formSchema, setFormSchema] = useState<FormDefinition | null>(null);
  const [workflowSteps, setWorkflowSteps] = useState<WorkflowStep[]>([]);
  const [loading, setLoading] = useState(false);
  const [action, setAction] = useState("");
  const [comments, setComments] = useState("");
  const [logs, setLogs] = useState<Log[]>([]);

  const addLog = (type: Log["type"], message: string) => {
    setLogs((prev) => [
      { type, message, timestamp: new Date().toLocaleTimeString() },
      ...prev,
    ]);
  };

  const [selectedStepDetails, setSelectedStepDetails] = useState<WorkflowStep | null>(null);

  const handleStepClick = (stepId: string) => {
    const step = workflowSteps.find(s => s.id === stepId);
    if (step) {
      setAction(step.name); // mantém seleção para progressão
      setSelectedStepDetails(step); // abre modal
      addLog("info", `🧭 Step "${step.name}" selecionado`);
    }
  };


  // --- Busca todos os tickets ---
  useEffect(() => {
    const fetchTickets = async () => {
      addLog("info", "🔄 Carregando tickets...");
      try {
        const data = await getTicket();
        setTickets(data);
        addLog("success", `✅ ${data.length} tickets carregados com sucesso`);
      } catch (err) {
        addLog("error", "❌ Erro ao buscar tickets");
        console.error("Erro ao buscar tickets:", err);
      }
    };
    fetchTickets();
  }, []);

  // Carregar dados do ticket selecionado
  useEffect(() => {
    if (!selectedTicketId) return;

    const loadTicket = async () => {
      setLoading(true);
      addLog("info", `🔄 Carregando dados do ticket ${selectedTicketId}...`);
      try {
        const ticket: Ticket = await getTicketById(selectedTicketId);
        setTicketData(ticket);
        addLog("success", `✅ Ticket ${ticket.ticket_number} carregado`);

        if (ticket.form_id) {
          addLog("info", "🔄 Carregando workflow do formulário...");
          try {
            const workflow: WorkflowWithSteps = await getWorkflowWithStepsByForm(ticket.form_id);
            setWorkflowSteps(workflow.steps.sort((a, b) => a.step_number - b.step_number));
            addLog(
              "success",
              `✅ Workflow "${workflow.name}" carregado com ${workflow.steps.length} steps`
            );
          } catch (err) {
            addLog("error", "❌ Erro ao carregar workflow do formulário");
            console.error(err);
          }
        }

        // Carregar schema do formulário (opcional)
        try {
          const schema = await getFormSchema(ticket.form_id);
          setFormSchema(schema);
          addLog("success", "✅ Schema carregado");
        } catch {
          addLog("info", "⚠️ Form schema não encontrado");
        }

      } catch (err) {
        addLog("error", "❌ Erro ao carregar ticket");
        console.error("Erro ao carregar ticket:", err);
      } finally {
        setLoading(false);
      }
    };

    loadTicket();
  }, [selectedTicketId]);

  const handleProgressSubmit = async (formValues: Record<string, any>) => {
    if (!ticketData) return;
    if (!action) {
      addLog("error", "⚠️ Ação obrigatória não informada");
      return;
    }
    try {
      addLog("info", `🔄 Enviando progresso do ticket ${ticketData.ticket_number}...`);
      await progressTicket(ticketData.ticket_id, {
        action,
        performed_by: "25f4f8eb-ff36-4564-9144-3dc2880fb058", // mock user id
        comments,
      });
      addLog("success", "✅ Ticket progredido com sucesso");
    } catch (err) {
      addLog("error", "❌ Erro ao progredir ticket");
      console.error("Erro ao progredir ticket:", err);
    }
  };

  return (
    <div className="space-y-4">
      <h2 className="text-lg font-semibold">Progredir Ticket</h2>

      {/* Seleção do ticket */}
      <div>
        <label className="block mb-2 font-medium">Escolha um ticket:</label>
        <select
          className="border rounded p-2 w-full"
          value={selectedTicketId || ""}
          onChange={(e) => setSelectedTicketId(e.target.value)}
        >
          <option value="">-- Selecione --</option>
          {tickets.map((t) => (
            <option key={t.ticket_id} value={t.ticket_id}>
              {t.ticket_number} - {t.title}
            </option>
          ))}
        </select>
      </div>

      {loading && <p className="text-blue-600">Carregando ticket...</p>}

      {/* Renderizar fluxo BPM
      <div>
        <h2>Visualização BPMN</h2>
        <BPMNViewer xml={bpmnXml} />
      </div>
     */}

      {/* TicketFlow */}
      {ticketData && workflowSteps.length > 0 && (
        <div className="mt-4">

          <TicketFlow
            formId={ticketData.form_id}
            progressions={ticketData.history}
            onNodeClick={handleStepClick}
          />
        </div>
      )}

      {/* Ticket + formulário */}
      {ticketData && formSchema && (
        <div className="mt-4 border rounded p-4 shadow space-y-4">
          <h3 className="font-bold">{ticketData.title}</h3>
          <p className="text-sm text-gray-600">{ticketData.description}</p>

          <TicketForm
            form={formSchema}
            initialValues={ticketData.form_data}
            onSubmit={handleProgressSubmit}
            showSubmitButton={false}
          />

          {/* Campos de ação e comentários */}
          <div className="space-y-2">
            {/* Ação */}
            <div>
              <label className="block mb-1 font-medium">Ação:</label>
              <select
                className="border rounded p-2 w-full"
                value={action}
                onChange={(e) => setAction(e.target.value)}
              >
                <option value="">Selecione...</option>
                {workflowSteps.map((step) => (
                  <option key={step.id} value={step.name}>
                    {step.name}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block mb-1 font-medium">Comentários:</label>
              <textarea
                className="border rounded p-2 w-full"
                rows={3}
                value={comments}
                onChange={(e) => setComments(e.target.value)}
              ></textarea>
            </div>

            <button
              className="bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded shadow"
              onClick={() => handleProgressSubmit(ticketData.form_data)}
            >
              🚀 Enviar Progresso
            </button>
          </div>
        </div>
      )}

      {/* Logs Visuais */}
      <div className="mt-6 border rounded p-4 bg-gray-50 max-h-60 overflow-y-auto">
        <h3 className="font-semibold mb-2">Logs</h3>
        <ul className="space-y-1 text-sm">
          {logs.map((log, idx) => (
            <li
              key={idx}
              className={
                log.type === "success"
                  ? "text-green-600"
                  : log.type === "error"
                    ? "text-red-600"
                    : "text-gray-700"
              }
            >
              [{log.timestamp}] {log.message}
            </li>
          ))}
        </ul>
      </div>

      {selectedStepDetails && (
        <div className="fixed inset-0 bg-black bg-opacity-30 flex items-center justify-center z-50">
          <div className="bg-white p-6 rounded shadow-lg w-96">
            <h3 className="text-lg font-bold mb-2">Detalhes do Step</h3>
            <p><strong>Nome:</strong> {selectedStepDetails.name}</p>
            <p><strong>Tipo de Ação:</strong> {selectedStepDetails.action_type}</p>
            <p><strong>Responsável:</strong> {selectedStepDetails.required_role}</p>
            {selectedStepDetails.timeout_hours && (
              <p><strong>Timeout:</strong> {selectedStepDetails.timeout_hours} horas</p>
            )}
            <button
              className="mt-4 bg-blue-500 text-white px-4 py-2 rounded"
              onClick={() => setSelectedStepDetails(null)}
            >
              Fechar
            </button>
          </div>
        </div>
      )}

    </div>
  );
}
