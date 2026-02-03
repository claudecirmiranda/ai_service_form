// src/components/TestPipeline/TicketProgressionPanel.tsx
import { useEffect, useState, useMemo } from "react";
import {
  getTicketById,
  getFormSchema,
  progressTicket,
  getTicket,
  getWorkflowWithStepsByForm,
  getTicketAttachments,
  downloadTicketAttachment,
  uploadTicketAttachment

} from "../../services/api";
import { FormDefinition } from "../../types/form";
import WorkflowFlowPreview from './WorkflowFlowPreview';

import { Dialog } from "@headlessui/react";

interface Ticket {
  ticket_id: string;
  ticket_number: string;
  title: string;
  description?: string;
  status: string;
  priority: string;
  category_id: string;
  form_id: string;
  history: TicketHistoryEntry[];
  form_data: Record<string, any>;
}

interface TicketHistoryEntry {
  action: string;
  performed_by: string;
  comments?: string;
  created_at: string;
  step_id?: string;
}

interface WorkflowStep {
  id: string;
  name: string;
  step_number: number;
  required_role: string;
  action_type: "manual" | "automatic";
  timeout_hours?: number;
  extra_data?: {
    step_type?: "task" | "gateway" | "start" | "end";
    conditions?: Array<{
      field: string;
      operator: string;
      value: any;
      next_step_number: number;
      label: string;
    }>;
    description?: string;
    end_type?: "success" | "rejection" | "terminate";
    next_step_number?: number;
  };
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
  const [showSuccessAlert, setShowSuccessAlert] = useState(false);
  const [showErrorAlert, setShowErrorAlert] = useState(false);
  const [alertMessage, setAlertMessage] = useState("");
  const [attachments, setAttachments] = useState<any[]>([]);
  const [selectedAttachment, setSelectedAttachment] = useState<any>(null);
  const [isOpen, setIsOpen] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const [zoom, setZoom] = useState(1);

  const addLog = (type: Log["type"], message: string) => {
    setLogs((prev) => [
      { type, message, timestamp: new Date().toLocaleTimeString() },
      ...prev,
    ]);
  };

  const showAlert = (type: "success" | "error", message: string) => {
    setAlertMessage(message);
    if (type === "success") {
      setShowSuccessAlert(true);
      setTimeout(() => setShowSuccessAlert(false), 5000);
    } else {
      setShowErrorAlert(true);
      setTimeout(() => setShowErrorAlert(false), 5000);
    }
  };

  const [selectedStepDetails, setSelectedStepDetails] = useState<WorkflowStep | null>(null);

  // Converter WorkflowStep do backend para formato do WorkflowFlowPreview
  const convertStepsForPreview = (steps: WorkflowStep[]) => {
    return steps.map(step => ({
      id: step.id,
      name: step.name,
      step_number: step.step_number,
      required_role: step.required_role,
      action_type: step.action_type,
      step_type: step.extra_data?.step_type || "task",
      timeout_hours: step.timeout_hours,
      metadata: {
        conditions: step.extra_data?.conditions,
        description: step.extra_data?.description,
        end_type: step.extra_data?.end_type,
        next_step_number: step.extra_data?.next_step_number
      }
    }));
  };

  const { currentStepId, completedStepIds } = useMemo(() => {
    if (!ticketData || !workflowSteps.length) {
      return { currentStepId: undefined, completedStepIds: [] };
    }

    // Normaliza histórico
    const historyActions = ticketData.history.map(h => h.action.toLowerCase().trim());
    const executedActions = new Set(historyActions);

    const completed: string[] = [];
    let current: string | undefined;

    // Descobre último step registrado no histórico
    const lastActionIndex = workflowSteps.findIndex(step =>
      step.name.toLowerCase().trim() === historyActions[historyActions.length - 1]?.toLowerCase()
    );

    for (let i = 0; i < workflowSteps.length; i++) {
      const step = workflowSteps[i];
      const stepNameNormalized = step.name.toLowerCase().trim();

      // Se step está no histórico OU está antes do último step registrado → concluído
      if (executedActions.has(stepNameNormalized) || (lastActionIndex !== -1 && i < lastActionIndex)) {
        completed.push(step.id);
      }

      // O "atual" é o último do histórico (ou primeiro não completado se não houver histórico)
      if (!current) {
        if (lastActionIndex === -1) {
          // Nenhum histórico → primeiro step
          current = workflowSteps[0].id;
        } else {
          current = workflowSteps[lastActionIndex].id;
        }
      }
    }

    return { currentStepId: current, completedStepIds: completed };
  }, [ticketData, workflowSteps]);


  // Busca todos os tickets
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


  // Carregar anexos do ticket
  const loadAttachments = async () => {
    const data = await getTicketAttachments(selectedTicketId);
    setAttachments(data);
  };

  useEffect(() => {
    if (selectedTicketId) {
      loadAttachments();
    }
  }, [ticketData]);

  // Selecionar arquivo
  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
    }
  };

  // Upload do anexo
  const handleUpload = async () => {
    if (!selectedFile) return;
    try {
      console.error("Anexando arquivo: ", selectedFile.name);
      await uploadTicketAttachment(
        selectedTicketId,
        selectedFile,
        "25f4f8eb-ff36-4564-9144-3dc2880fb058", // userId fake por enquanto
        selectedFile.name
      );
      setSelectedFile(null);
      loadAttachments();
      alert("Arquivo anexado com sucesso!");
    } catch (err) {
      console.error("Erro ao enviar anexo:", err);
      alert("Falha ao enviar anexo.");
    }
  };

  useEffect(() => {
    const loadData = async () => {
      const data = await getTicketById(selectedTicketId);
      setTicketData(data);

      const attachs = await getTicketAttachments(selectedTicketId);
      setAttachments(attachs);
    };
    loadData();
  }, [selectedTicketId]);

  const handleOpenAttachment = (attachment: any) => {
    setSelectedAttachment(attachment);
    setIsOpen(true);
  };

  const handleProgressSubmit = async (formValues: Record<string, any>) => {
    if (!ticketData) return;
    if (!action) {
      addLog("error", "⚠️ Ação obrigatória não informada");
      showAlert("error", "Por favor, selecione uma ação antes de prosseguir.");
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
      showAlert("success", `Ticket ${ticketData.ticket_number} progredido com sucesso!`);

      // Limpar campos após sucesso
      setAction("");
      setComments("");

      // Recarregar dados do ticket para atualizar o histórico
      try {
        const updatedTicket: Ticket = await getTicketById(ticketData.ticket_id);
        setTicketData(updatedTicket);
        addLog("success", "✅ Dados do ticket atualizados");
      } catch (refreshErr) {
        addLog("error", "⚠️ Erro ao atualizar dados do ticket");
        console.error("Erro ao atualizar ticket:", refreshErr);
      }

    } catch (err) {
      addLog("error", "❌ Erro ao progredir ticket");
      showAlert("error", "Ocorreu um erro ao progredir o ticket. Tente novamente.");
      console.error("Erro ao progredir ticket:", err);
    }
  };

  const renderTicketInfo = () => (
    <div className="bg-white border rounded-lg p-6 shadow-sm space-y-6">
      {/* Cabeçalho */}
      <div className="flex items-start justify-between mb-4">
        <div>
          <h3 className="text-xl font-bold text-gray-900">
            {ticketData!.title}
          </h3>
          <p className="text-sm text-gray-500 mt-1">
            #{ticketData!.ticket_number}
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <span
            className={`px-3 py-1 rounded-full text-sm font-medium ${
              ticketData!.status === "open"
                ? "bg-green-100 text-green-800"
                : ticketData!.status === "pending"
                ? "bg-yellow-100 text-yellow-800"
                : "bg-gray-100 text-gray-800"
            }`}
          >
            {ticketData!.status.toUpperCase()}
          </span>
          <span
            className={`px-3 py-1 rounded-full text-sm font-medium ${
              ticketData!.priority === "high"
                ? "bg-red-100 text-red-800"
                : ticketData!.priority === "medium"
                ? "bg-yellow-100 text-yellow-800"
                : "bg-blue-100 text-blue-800"
            }`}
          >
            {ticketData!.priority.toUpperCase()}
          </span>
        </div>
      </div>

      {/* Descrição */}
      {ticketData!.description && (
        <div>
          <h4 className="font-medium text-gray-700 mb-2">Descrição:</h4>
          <p className="text-gray-600 bg-gray-50 p-3 rounded">
            {ticketData!.description}
          </p>
        </div>
      )}

      {/* Dados do formulário */}
      {ticketData!.form_data &&
        Object.keys(ticketData!.form_data).length > 0 && (
          <div>
            <h4 className="font-medium text-gray-700 mb-2">
              Dados do Formulário:
            </h4>
            <div className="bg-gray-50 p-3 rounded space-y-2">
              {Object.entries(ticketData!.form_data).map(([key, value]) => (
                <div key={key} className="flex">
                  <span className="font-medium text-gray-600 w-1/3">
                    {key}:
                  </span>
                  <span className="text-gray-800">{String(value)}</span>
                </div>
              ))}
            </div>
          </div>
        )}

      {/* Anexos */}
      <div>
        <h4 className="font-medium text-gray-700 mb-2">Anexos:</h4>

        <div className="flex space-x-2 items-center mb-3">
          <input type="file" onChange={handleFileChange} />
          <button
            onClick={handleUpload}
            className="bg-green-600 text-white px-3 py-1 rounded hover:bg-green-700"
            disabled={!selectedFile}
          >
            Adicionar Anexo
          </button>
        </div>

        <ul className="space-y-1">
          {attachments.map((att) => (
            <li
              key={att.id}
              className="flex justify-between items-center bg-gray-100 p-2 rounded"
            >
              <span>{att.original_filename}</span>
              <button
                onClick={() => handleOpenAttachment(att)}
                className="text-blue-600 underline"
              >
                Abrir
              </button>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );


  const renderTicketHistory = () => (
    <div className="bg-white border rounded-lg p-6 shadow-sm">
      <h4 className="font-bold text-gray-900 mb-4 flex items-center">
        <span className="mr-2">📋</span>
        Histórico do Ticket
      </h4>

      {ticketData!.history && ticketData!.history.length > 0 ? (
        <div className="space-y-3">
          {ticketData!.history.map((entry: any, index: number) => (
            <div key={index} className="border-l-4 border-blue-200 pl-4 py-2">
              <div className="flex items-center justify-between mb-1">
                <span className="font-medium text-gray-700">{entry.action || 'Ação não especificada'}</span>
                <span className="text-sm text-gray-500">{entry.created_at || 'Data não informada'}</span>
              </div>
              {entry.comments && (
                <p className="text-gray-600 text-sm">{entry.comments}</p>
              )}
              {entry.performed_by && (
                <p className="text-xs text-gray-500 mt-1">Por: {entry.performed_by}</p>
              )}
            </div>
          ))}
        </div>
      ) : (
          <p className="text-gray-500 italic">Nenhum histórico disponível para este ticket.</p>
        )}
    </div>
  );

  const renderProgressForm = () => (
    <div className="bg-white border rounded-lg p-6 shadow-sm">
      <h4 className="font-bold text-gray-900 mb-4 flex items-center">
        <span className="mr-2">🚀</span>
        Progredir Ticket
      </h4>

      <div className="space-y-4">
        {/* Ação */}
        <div>
          <label className="block mb-2 font-medium text-gray-700">Próxima Ação:</label>
          <select
            className="border border-gray-300 rounded-lg p-3 w-full focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            value={action}
            onChange={(e) => setAction(e.target.value)}
          >
            <option value="">Selecione uma ação...</option>
            {workflowSteps.map((step) => (
              <option key={step.id} value={step.name}>
                {step.name} - {step.action_type}
              </option>
            ))}
          </select>
        </div>

        {/* Comentários */}
        <div>
          <label className="block mb-2 font-medium text-gray-700">Comentários:</label>
          <textarea
            className="border border-gray-300 rounded-lg p-3 w-full focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            rows={4}
            value={comments}
            onChange={(e) => setComments(e.target.value)}
            placeholder="Adicione comentários sobre esta progressão..."
          ></textarea>
        </div>

        <button
          className="w-full bg-blue-600 hover:bg-blue-700 text-white font-medium px-6 py-3 rounded-lg shadow transition-colors duration-200 flex items-center justify-center disabled:bg-gray-400 disabled:cursor-not-allowed"
          onClick={() => handleProgressSubmit(ticketData!.form_data)}
          disabled={!action}
        >
          <span className="mr-2">🚀</span>
          Enviar Progresso
        </button>
      </div>
    </div>
  );

  return (
    <div className="max-w-7xl mx-auto p-6 space-y-6">
      {/* Alertas de Sucesso/Erro */}
      {showSuccessAlert && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-4 flex items-center justify-between animate-pulse">
          <div className="flex items-center">
            <span className="text-green-600 mr-3 text-xl">✅</span>
            <span className="text-green-800 font-medium">{alertMessage}</span>
          </div>
          <button
            onClick={() => setShowSuccessAlert(false)}
            className="text-green-600 hover:text-green-800"
          >
            ✕
          </button>
        </div>
      )}

      {showErrorAlert && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-center justify-between animate-pulse">
          <div className="flex items-center">
            <span className="text-red-600 mr-3 text-xl">❌</span>
            <span className="text-red-800 font-medium">{alertMessage}</span>
          </div>
          <button
            onClick={() => setShowErrorAlert(false)}
            className="text-red-600 hover:text-red-800"
          >
            ✕
          </button>
        </div>
      )}

      {/* Header */}
      <div className="bg-white border rounded-lg p-6 shadow-sm">
        <h2 className="text-2xl font-bold text-gray-900 mb-4">Progressão de Tickets</h2>

        {/* Seleção do ticket */}
        <div>
          <label className="block mb-2 font-medium text-gray-700">Escolha um ticket:</label>
          <select
            className="border border-gray-300 rounded-lg p-3 w-full max-w-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            value={selectedTicketId || ""}
            onChange={(e) => setSelectedTicketId(e.target.value)}
          >
            <option value="">-- Selecione um ticket --</option>
            {tickets.map((t) => (
              <option key={t.ticket_id} value={t.ticket_id}>
                {t.ticket_number} - {t.title}
              </option>
            ))}
          </select>
        </div>
      </div>

      {loading && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <p className="text-blue-700 flex items-center">
            <span className="animate-spin mr-2">⏳</span>
            Carregando dados do ticket...
          </p>
        </div>
      )}

      {ticketData && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Coluna Principal - Informações e Workflow */}
          <div className="lg:col-span-2 space-y-6">
            {/* Informações do Ticket */}
            {renderTicketInfo()}

            {/* Workflow Visual com Progresso */}
            {workflowSteps.length > 0 && (
              <div className="bg-white border rounded-lg p-6 shadow-sm">
                <div className="flex items-center justify-between mb-4">
                  <h4 className="font-bold text-gray-900 flex items-center">
                    <span className="mr-2">🔄</span>
                    Fluxo do Workflow
                  </h4>
                  <div className="flex items-center space-x-3">
                    <div className="text-sm text-gray-600">
                      {completedStepIds.length} / {workflowSteps.length} concluídos
                    </div>
                    {currentStepId && (
                      <div className="bg-blue-100 text-blue-800 text-xs font-medium px-2 py-1 rounded-full">
                        Step Atual
                      </div>
                    )}
                  </div>
                </div>

                <div className="bg-gray-50 rounded-lg overflow-hidden">
                  <WorkflowFlowPreview
                    steps={convertStepsForPreview(workflowSteps)}
                    currentStepId={currentStepId}
                    completedStepIds={completedStepIds}
                    highlightCurrent={true}
                  />
                </div>

                {/* Legenda Expandida */}
                <div className="mt-4 pt-4 border-t">
                  <div className="grid grid-cols-2 gap-3 text-xs">
                    <div className="space-y-2">
                      <div className="font-medium text-gray-700 mb-1">Tipos de Steps:</div>
                      <div className="flex items-center space-x-2">
                        <span>🚀</span>
                        <span className="text-gray-600">Início</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <span>📋</span>
                        <span className="text-gray-600">Tarefa</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <span>🔀</span>
                        <span className="text-gray-600">Gateway (Decisão)</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <span>✅❌⏹️</span>
                        <span className="text-gray-600">Finais</span>
                      </div>
                    </div>
                    <div className="space-y-2">
                      <div className="font-medium text-gray-700 mb-1">Status:</div>
                      <div className="flex items-center space-x-2">
                        <div className="w-4 h-4 rounded-full bg-blue-400 border-2 border-blue-600"></div>
                        <span className="text-gray-600">Step Atual (com anel azul)</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-4 h-4 rounded-full bg-green-600 text-white text-xs flex items-center justify-center">✓</div>
                        <span className="text-gray-600">Step Concluído</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-8 h-0.5 bg-gray-400"></div>
                        <span className="text-gray-600">Fluxo pendente</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-8 h-0.5 bg-gray-800"></div>
                        <span className="text-gray-600">Fluxo percorrido</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Histórico do Ticket */}
            {renderTicketHistory()}
          </div>

          {/* Sidebar - Formulário de Progressão */}
          <div className="space-y-6">
            {/* Formulário de Progressão */}
            {renderProgressForm()}

            {/* Logs */}
            <div className="bg-white border rounded-lg p-6 shadow-sm">
              <h4 className="font-bold text-gray-900 mb-4 flex items-center">
                <span className="mr-2">📝</span>
                Logs do Sistema
              </h4>
              <div className="bg-gray-50 rounded-lg p-4 max-h-60 overflow-y-auto">
                {logs.length > 0 ? (
                  <ul className="space-y-2 text-sm">
                    {logs.map((log, idx) => (
                      <li
                        key={idx}
                        className={`p-2 rounded ${log.type === "success"
                          ? "bg-green-100 text-green-700"
                          : log.type === "error"
                            ? "bg-red-100 text-red-700"
                            : "bg-blue-100 text-blue-700"
                          }`}
                      >
                        <div className="flex justify-between items-start">
                          <span className="flex-1">{log.message}</span>
                          <span className="text-xs opacity-70 ml-2">{log.timestamp}</span>
                        </div>
                      </li>
                    ))}
                  </ul>
                ) : (
                    <p className="text-gray-500 italic text-sm">Nenhum log disponível</p>
                  )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Modal de Detalhes do Step */}
      {selectedStepDetails && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white p-6 rounded-lg shadow-xl w-full max-w-md">
            <h3 className="text-xl font-bold text-gray-900 mb-4">Detalhes do Step</h3>

            <div className="space-y-3">
              <div>
                <span className="font-medium text-gray-600">Nome:</span>
                <p className="text-gray-800">{selectedStepDetails.name}</p>
              </div>

              <div>
                <span className="font-medium text-gray-600">Tipo de Ação:</span>
                <p className="text-gray-800">{selectedStepDetails.action_type}</p>
              </div>

              <div>
                <span className="font-medium text-gray-600">Responsável:</span>
                <p className="text-gray-800">{selectedStepDetails.required_role}</p>
              </div>

              {selectedStepDetails.timeout_hours && (
                <div>
                  <span className="font-medium text-gray-600">Timeout:</span>
                  <p className="text-gray-800">{selectedStepDetails.timeout_hours} horas</p>
                </div>
              )}
            </div>

            <button
              className="mt-6 w-full bg-blue-600 hover:bg-blue-700 text-white font-medium px-4 py-2 rounded-lg transition-colors duration-200"
              onClick={() => setSelectedStepDetails(null)}
            >
              Fechar
            </button>
          </div>
        </div>
      )}

      {/* Modal de Preview */}
      <Dialog open={isOpen} onClose={() => setIsOpen(false)} className="relative z-50">
        <div className="fixed inset-0 bg-black/50" aria-hidden="true" />
        <div className="fixed inset-0 flex items-center justify-center p-4">
          <Dialog.Panel className="bg-white rounded-lg shadow-lg max-w-3xl w-full p-6">
            <Dialog.Title className="text-lg font-semibold">
              {selectedAttachment?.original_filename}
            </Dialog.Title>

            <div className="mt-4">
              {selectedAttachment?.storage_url &&
              selectedAttachment.mime_type?.startsWith("image/") ? (
                <img
                  src={selectedAttachment.storage_url}
                  alt="preview"
                  className="max-h-[32rem] mx-auto rounded shadow"
                />
              ) : selectedAttachment?.storage_url &&
                selectedAttachment.mime_type === "application/pdf" ? (
                <iframe
                  src={selectedAttachment.storage_url}
                  className="w-full h-[32rem] rounded"
                  title="PDF Preview"
                />
              ) : (
                <a
                  href={selectedAttachment?.storage_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-600 underline"
                >
                  Baixar arquivo
                </a>
              )}
            </div>

            <div className="mt-6 flex justify-end">
              <button
                onClick={() => setIsOpen(false)}
                className="bg-gray-600 text-white px-4 py-2 rounded hover:bg-gray-700"
              >
                Fechar
              </button>
            </div>
          </Dialog.Panel>
        </div>
      </Dialog>

    </div>
  );
}