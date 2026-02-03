// src/components/TestPipeline/FormWorkflowManager.tsx
import { useEffect, useState } from "react";
import {
  getForms,
  getFormSchema,
  getWorkflows,
  generateWorkflow,
  getWorkflowWithStepsByForm,
  createWorkflow,
  createWorkflowStep,
  updateWorkflowStep,
  deleteWorkflowStep
} from "../../services/api";
import { FormDefinition } from "../../types/form";
import TicketForm from "../TicketForm/TicketForm";
// Importar o componente no topo do FormWorkflowManager.tsx
import WorkflowFlowPreview from './WorkflowFlowPreview';
import { toast } from "sonner";

interface WorkflowCondition {
  field: string;
  operator: "==" | "!=" | ">=" | "<" | ">" | "<=" | "contains" | "not_contains";
  value: any;
  next_step_number: number;
  label: string; // Para exibição humana, ex: "Aprovado", "Rejeitado"
}

interface WorkflowStepInput {
  id?: string;
  name: string;
  required_role: string;
  action_type: "manual" | "automatic";
  step_type: "task" | "gateway" | "start" | "end";
  timeout_hours?: number;
  metadata?: {
    conditions?: WorkflowCondition[];
    description?: string;
    end_type?: "success" | "rejection" | "terminate";
    next_step_number?: number;
  };
}

export default function FormWorkflowManager() {
  const [forms, setForms] = useState<FormDefinition[]>([]);
  const [selectedFormId, setSelectedFormId] = useState<string | null>(null);
  const [formSchema, setFormSchema] = useState<FormDefinition | null>(null);
  const [loadingForms, setLoadingForms] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<any>(null);

  // Workflow state
  const [workflowId, setWorkflowId] = useState<string | null>(null);
  const [workflowName, setWorkflowName] = useState("");
  const [steps, setSteps] = useState<WorkflowStepInput[]>([]);

  // Estado para pré-visualização
  const [showPreview, setShowPreview] = useState(false);

  // Carrega lista de forms
  useEffect(() => {
    const loadForms = async () => {
      try {
        const res = await getForms();
        setForms(res);
      } catch (err) {
        console.error("Erro ao carregar formulários:", err);
      } finally {
        setLoadingForms(false);
      }
    };
    loadForms();
  }, []);

  // Carrega schema do form selecionado
  useEffect(() => {
    if (!selectedFormId) return;
    const loadSchemaAndWorkflow = async () => {
      try {
        const schema = await getFormSchema(selectedFormId);
        setFormSchema(schema);

        // Tenta buscar workflow existente
        const wf = await getWorkflowWithStepsByForm(selectedFormId);
        if (wf && wf.steps) {
          setWorkflowId(wf.id);
          setWorkflowName(wf.name);

          // Converter steps do backend para o formato do frontend
          const convertedSteps = wf.steps.map((step: any) => ({
            id: step.id,
            name: step.name,
            required_role: step.required_role,
            action_type: step.action_type || "manual",
            step_type: step.extra_data?.step_type || "task",
            timeout_hours: step.timeout_hours,
            metadata: step.extra_data || {}
          }));

          setSteps(convertedSteps);
        } else {
          setWorkflowId(null);
          setWorkflowName("");
          setSteps([]);
        }
      } catch (err) {
        console.error("Erro ao carregar schema/workflow:", err);
      }
    };
    loadSchemaAndWorkflow();
  }, [selectedFormId]);

  const addStep = () => {
    const newStep: WorkflowStepInput = {
      name: "",
      required_role: "",
      action_type: "manual",
      step_type: "task",
      metadata: {}
    };
    setSteps([...steps, newStep]);
  };

  const updateStep = (index: number, field: keyof WorkflowStepInput, value: any) => {
    const updated = [...steps];
    updated[index] = { ...updated[index], [field]: value };
    setSteps(updated);
  };

  const updateStepMetadata = (index: number, metadataField: string, value: any) => {
    const updated = [...steps];
    updated[index] = {
      ...updated[index],
      metadata: {
        ...updated[index].metadata,
        [metadataField]: value
      }
    };
    setSteps(updated);
  };

  const addCondition = (stepIndex: number) => {
    const updated = [...steps];
    const currentConditions = updated[stepIndex].metadata?.conditions || [];
    const newCondition: WorkflowCondition = {
      field: "",
      operator: "==",
      value: "",
      next_step_number: 1,
      label: ""
    };

    updateStepMetadata(stepIndex, "conditions", [...currentConditions, newCondition]);
  };

  const updateCondition = (stepIndex: number, conditionIndex: number, field: keyof WorkflowCondition, value: any) => {
    const updated = [...steps];
    const conditions = [...(updated[stepIndex].metadata?.conditions || [])];
    conditions[conditionIndex] = { ...conditions[conditionIndex], [field]: value };
    updateStepMetadata(stepIndex, "conditions", conditions);
  };

  const removeCondition = (stepIndex: number, conditionIndex: number) => {
    const updated = [...steps];
    const conditions = updated[stepIndex].metadata?.conditions || [];
    const filteredConditions = conditions.filter((_, idx) => idx !== conditionIndex);
    updateStepMetadata(stepIndex, "conditions", filteredConditions);
  };

  const removeStep = async (index: number) => {
    const step = steps[index];
    if (step.id && workflowId) {
      try {
        await deleteWorkflowStep(step.id);
      } catch (err) {
        console.error("Erro ao deletar step:", err);
      }
    }
    setSteps(steps.filter((_, i) => i !== index));
  };

  const [loadingWorkflow, setLoadingWorkflow] = useState(false);

    const loadFeriasTemplate = async () => {
    try {
      setLoadingWorkflow(true);
  
      const workflow = await generateWorkflow(selectedFormId);
      console.log("Workflow retornado pelo Agent:", workflow);
  
      if (!workflow.steps || !Array.isArray(workflow.steps)) {
        toast.error("O Agent retornou um JSON sem steps válidos.");
        return;
      }
  
      // Transformação igual ao PreviewPage
      const transformedStepsOld = workflow.steps.map((step) => ({
        ...step,
        step_type: step.extra_data?.step_type || "task",
        metadata: {
          conditions: step.extra_data?.conditions || [],
          description: step.extra_data?.description,
          end_type: step.extra_data?.end_type,
          next_step_number: step.extra_data?.next_step_number,
        },
      }));
  
      // Converter steps do backend para o formato do frontend
      const transformedSteps = workflow.steps.map((step: any) => ({
        id: null,
        name: step.name,
        required_role: step.required_role,
        action_type: step.action_type || "manual",
        step_type: step.extra_data?.step_type || "task",
        timeout_hours: step.timeout_hours,
        metadata: step.extra_data || {}
      }));


      setSteps(transformedSteps);
      setWorkflowName(workflow.name || "Workflow Sugerido");
  
      toast.success("Workflow carregado com sucesso!");
    } catch (err: any) {
      console.error(err);
      toast.error("Falha ao carregar workflow do Agent.");
    } finally {
      setLoadingWorkflow(false);
    }
  };
  

  const loadFeriasTemplateOld = () => {
    const feriasSteps: WorkflowStepInput[] = [
      {
        name: "Solicitação Criada",
        required_role: "Funcionário",
        action_type: "manual",
        step_type: "start",
        metadata: { description: "Funcionário cria solicitação de férias" }
      },
      {
        name: "Validação Inicial",
        required_role: "RH",
        action_type: "manual",
        step_type: "task",
        timeout_hours: 24,
        metadata: { description: "RH faz validação inicial dos dados" }
      },
      {
        name: "Dados Válidos?",
        required_role: "Sistema",
        action_type: "automatic",
        step_type: "gateway",
        metadata: {
          description: "Verificação se os dados estão válidos",
          conditions: [
            {
              field: "dados_validos",
              operator: "==",
              value: false,
              next_step_number: 4,
              label: "Inválidos"
            },
            {
              field: "dados_validos",
              operator: "==",
              value: true,
              next_step_number: 5,
              label: "Válidos"
            }
          ]
        }
      },
      {
        name: "Correção de Dados",
        required_role: "Funcionário",
        action_type: "manual",
        step_type: "task",
        timeout_hours: 48,
        metadata: { description: "Funcionário corrige dados -> volta para step 2" }
      },
      {
        name: "Verificação de Saldo",
        required_role: "DP",
        action_type: "manual",
        step_type: "task",
        timeout_hours: 24,
        metadata: { description: "DP verifica saldo de férias disponível" }
      },
      {
        name: "Tem Saldo Suficiente?",
        required_role: "Sistema",
        action_type: "automatic",
        step_type: "gateway",
        metadata: {
          description: "Verificação de saldo suficiente",
          conditions: [
            {
              field: "saldo_suficiente",
              operator: "==",
              value: false,
              next_step_number: 7,
              label: "Não"
            },
            {
              field: "saldo_suficiente",
              operator: "==",
              value: true,
              next_step_number: 8,
              label: "Sim"
            }
          ]
        }
      },
      {
        name: "Rejeição por Saldo",
        required_role: "Sistema",
        action_type: "automatic",
        step_type: "end",
        metadata: {
          description: "Processo finalizado por falta de saldo",
          end_type: "rejection"
        }
      },
      {
        name: "Aprovação Gestor",
        required_role: "Gestor",
        action_type: "manual",
        step_type: "task",
        timeout_hours: 72,
        metadata: { description: "Gestor analisa e aprova/rejeita solicitação" }
      },
      {
        name: "Gestor Aprovou?",
        required_role: "Sistema",
        action_type: "automatic",
        step_type: "gateway",
        metadata: {
          description: "Verificação da aprovação gerencial",
          conditions: [
            {
              field: "aprovado_gestor",
              operator: "==",
              value: false,
              next_step_number: 10,
              label: "Não"
            },
            {
              field: "aprovado_gestor",
              operator: "==",
              value: true,
              next_step_number: 11,
              label: "Sim"
            }
          ]
        }
      },
      {
        name: "Rejeição Gerencial",
        required_role: "Sistema",
        action_type: "automatic",
        step_type: "end",
        metadata: {
          description: "Processo finalizado por rejeição gerencial",
          end_type: "rejection"
        }
      },
      {
        name: "Processamento Final",
        required_role: "RH",
        action_type: "manual",
        step_type: "task",
        timeout_hours: 24,
        metadata: { description: "RH faz processamento final das férias" }
      },
      {
        name: "Férias Aprovada",
        required_role: "Sistema",
        action_type: "automatic",
        step_type: "end",
        metadata: {
          description: "Processo concluído com sucesso",
          end_type: "success"
        }
      }
    ];

    setSteps(feriasSteps);
    setWorkflowName("Fluxo Solicitação de Férias");
  };

  // Salvar workflow e steps
  const handleSaveWorkflow = async () => {
    try {
      setSubmitting(true);

      let wfId = workflowId;
      if (!wfId) {
        // Criar novo workflow para o form
        const wf = await createWorkflow({
          name: workflowName || `Workflow do formulário ${formSchema?.name}`,
          form_id: selectedFormId!, // usando ticket_id como form_id
        });
        wfId = wf.id;
        setWorkflowId(wfId);
      }

      // Criar ou atualizar os steps
      for (let i = 0; i < steps.length; i++) {
        const step = steps[i];
        const stepData = {
          name: step.name,
          required_role: step.required_role,
          step_number: i + 1,
          action_type: step.action_type,
          timeout_hours: step.timeout_hours,
          extra_data: {
            ...step.metadata,
            step_type: step.step_type
          }
        };

        if (step.id) {
          await updateWorkflowStep(step.id, stepData);
        } else {
          await createWorkflowStep(wfId!, stepData);
        }
      }

      alert("✅ Workflow salvo com sucesso!");
      setResult({ success: true, data: { workflowId: wfId, steps } });

    } catch (err) {
      console.error("Erro ao salvar workflow:", err);
      alert("❌ Erro ao salvar workflow/steps");
      setResult({ success: false });
    } finally {
      setSubmitting(false);
    }
  };

  const getStepTypeColor = (stepType: string) => {
    switch (stepType) {
      case "start": return "bg-green-100 border-green-300";
      case "gateway": return "bg-yellow-100 border-yellow-300";
      case "end": return "bg-red-100 border-red-300";
      default: return "bg-blue-100 border-blue-300";
    }
  };

  const getStepTypeIcon = (stepType: string) => {
    switch (stepType) {
      case "start": return "🚀";
      case "gateway": return "🔀";
      case "end": return "🏁";
      default: return "📋";
    }
  };

  return (
    <div className="space-y-6 max-w-6xl mx-auto p-6">
      <div className="bg-white shadow-sm rounded-lg p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Gerenciar Workflow por Formulário</h2>

        {loadingWorkflow && (
          <div className="fixed inset-0 flex items-center justify-center bg-black bg-opacity-40 z-50">
            <div className="bg-white p-6 rounded-lg shadow-lg flex items-center space-x-3">
              <svg
                className="animate-spin h-6 w-6 text-blue-600"
                xmlns="http://www.w3.org/2000/svg"
                fill="none"
                viewBox="0 0 24 24"
              >
                <circle
                  className="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  strokeWidth="4"
                />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8v8H4z"
                />
              </svg>
              <span className="text-gray-700 font-medium">
                Gerando workflow, aguarde...
                        </span>
            </div>
          </div>
        )}

        {/* Seleção do form */}
        {loadingForms ? (
          <div className="text-center py-4">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
            <p className="mt-2 text-gray-600">Carregando formulários...</p>
          </div>
        ) : (
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Selecione um formulário:
            </label>
              <select
                className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                value={selectedFormId || ""}
                onChange={(e) => setSelectedFormId(e.target.value)}
              >
                <option value="">-- Escolha um formulário --</option>
                {forms.map((f) => (
                  <option key={f.id} value={f.id}>
                    {f.name}
                  </option>
                ))}
              </select>
            </div>
          )}

        {selectedFormId && (
          <>
            {/* Nome do Workflow */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Nome do Workflow:
              </label>
              <input
                type="text"
                className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                value={workflowName}
                onChange={(e) => setWorkflowName(e.target.value)}
                placeholder="Ex: Fluxo Solicitação de Férias"
              />
            </div>

            {/* Botões de ação */}
            <div className="flex flex-wrap gap-3 mb-6">
              <button
                type="button"
                className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors"
                onClick={addStep}
              >
                + Adicionar Step
              </button>
              <button
                type="button"
                className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors"
                onClick={loadFeriasTemplate}
              >
                📋 Carregar Template pela IA
              </button>
              <button
                type="button"
                className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors"
                onClick={() => setShowPreview(!showPreview)}
              >
                {showPreview ? "Ocultar" : "Mostrar"} Pré-visualização
              </button>
            </div>

            {/* Pré-visualização do fluxo */}
            {showPreview && steps.length > 0 && (
              <div className="mb-6">
                <div className="flex items-center justify-between mb-4">
                  <h4 className="text-lg font-medium text-gray-900">Visualização do Fluxo:</h4>
                  <div className="flex items-center space-x-3">
                    <span className="text-sm text-gray-600">
                      {steps.length} steps • {steps.filter(s => s.step_type === 'gateway').length} gateways
                    </span>
                    <button
                      type="button"
                      className="text-sm text-blue-600 hover:text-blue-800"
                      onClick={() => setShowPreview(false)}
                    >
                      Fechar Preview
                    </button>
                  </div>
                </div>

                <div className="border rounded-lg overflow-hidden shadow-sm">
                  <WorkflowFlowPreview steps={steps} />
                </div>

                {/* Legenda */}
                <div className="mt-3 text-xs text-gray-600 flex flex-wrap gap-4">
                  <div className="flex items-center space-x-1">
                    <span>🚀</span>
                    <span>Início</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <span>📋</span>
                    <span>Tarefa</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <span>🔀</span>
                    <span>Gateway</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <span>✅❌⏹️</span>
                    <span>Finais</span>
                  </div>
                  <div className="ml-4 text-gray-500">
                    <span>Verde: fluxo positivo • Vermelho: fluxo negativo • Cinza: sequencial</span>
                  </div>
                </div>
              </div>
            )}

            {/* Steps */}
            <div className="space-y-4">
              <h4 className="text-lg font-medium text-gray-900">Steps do Workflow:</h4>
              {steps.map((step, idx) => (
                <div key={idx} className={`border-2 rounded-lg p-4 ${getStepTypeColor(step.step_type)}`}>
                  {/* Header do Step */}
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center space-x-3">
                      <span className="bg-white px-3 py-1 rounded-full text-sm font-bold text-gray-700">
                        Step {idx + 1}
                      </span>
                      <span className="text-2xl">{getStepTypeIcon(step.step_type)}</span>
                    </div>
                    <button
                      type="button"
                      className="bg-red-500 hover:bg-red-600 text-white px-3 py-1 rounded text-sm transition-colors"
                      onClick={() => removeStep(idx)}
                    >
                      Remover
                    </button>
                  </div>

                  {/* Campos básicos */}
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Nome do Step:
                      </label>
                      <input
                        type="text"
                        className="block w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
                        value={step.name}
                        onChange={(e) => updateStep(idx, "name", e.target.value)}
                        placeholder="Ex: Aprovação Gestor"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Responsável:
                      </label>
                      <input
                        type="text"
                        className="block w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
                        value={step.required_role}
                        onChange={(e) => updateStep(idx, "required_role", e.target.value)}
                        placeholder="Ex: Gestor, RH, Sistema"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Tipo de Step:
                      </label>
                      <select
                        className="block w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
                        value={step.step_type}
                        onChange={(e) => updateStep(idx, "step_type", e.target.value)}
                      >
                        <option value="start">🚀 Start</option>
                        <option value="task">📋 Task</option>
                        <option value="gateway">🔀 Gateway</option>
                        <option value="end">🏁 End</option>
                      </select>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Ação:
                      </label>
                      <select
                        className="block w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
                        value={step.action_type}
                        onChange={(e) => updateStep(idx, "action_type", e.target.value)}
                      >
                        <option value="manual">Manual</option>
                        <option value="automatic">Automático</option>
                      </select>
                    </div>
                  </div>

                  {/* Timeout para tasks */}
                  {step.step_type === "task" && (
                    <div className="mb-4">
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Timeout (horas):
                      </label>
                      <input
                        type="number"
                        className="block w-32 px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
                        value={step.timeout_hours || ""}
                        onChange={(e) => updateStep(idx, "timeout_hours", e.target.value ? parseInt(e.target.value) : undefined)}
                        placeholder="24"
                      />
                    </div>
                  )}

                  {/* Descrição */}
                  <div className="mb-4">
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Descrição:
                    </label>
                    <textarea
                      className="block w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
                      rows={2}
                      value={step.metadata?.description || ""}
                      onChange={(e) => updateStepMetadata(idx, "description", e.target.value)}
                      placeholder="Descreva o que acontece neste step..."
                    />
                  </div>

                  {/* Condições para gateways */}
                  {step.step_type === "gateway" && (
                    <div className="border-t pt-4">
                      <div className="flex items-center justify-between mb-3">
                        <h5 className="font-medium text-gray-900">Condições do Gateway:</h5>
                        <button
                          type="button"
                          className="bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded text-sm transition-colors"
                          onClick={() => addCondition(idx)}
                        >
                          + Condição
                        </button>
                      </div>

                      <div className="space-y-3">
                        {(step.metadata?.conditions || []).map((condition, cIdx) => (
                          <div key={cIdx} className="bg-white p-3 rounded border">
                            <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
                              <div>
                                <label className="block text-xs font-medium text-gray-700 mb-1">Campo:</label>
                                <input
                                  type="text"
                                  className="block w-full px-2 py-1 border border-gray-300 rounded text-sm"
                                  value={condition.field}
                                  onChange={(e) => updateCondition(idx, cIdx, "field", e.target.value)}
                                  placeholder="dados_validos"
                                />
                              </div>

                              <div>
                                <label className="block text-xs font-medium text-gray-700 mb-1">Operador:</label>
                                <select
                                  className="block w-full px-2 py-1 border border-gray-300 rounded text-sm"
                                  value={condition.operator}
                                  onChange={(e) => updateCondition(idx, cIdx, "operator", e.target.value)}
                                >
                                  <option value="==">=</option>
                                  <option value="!=">≠</option>
                                  <option value=">=">=</option>
                                  <option value="<=">≤</option>
                                  <option value=">">&gt;</option>
                                  <option value="<">&lt;</option>
                                </select>
                              </div>

                              <div>
                                <label className="block text-xs font-medium text-gray-700 mb-1">Valor:</label>
                                <input
                                  type="text"
                                  className="block w-full px-2 py-1 border border-gray-300 rounded text-sm"
                                  value={condition.value}
                                  onChange={(e) => updateCondition(idx, cIdx, "value", e.target.value)}
                                  placeholder="true"
                                />
                              </div>

                              <div>
                                <label className="block text-xs font-medium text-gray-700 mb-1">Próximo Step:</label>
                                <input
                                  type="number"
                                  className="block w-full px-2 py-1 border border-gray-300 rounded text-sm"
                                  value={condition.next_step_number}
                                  onChange={(e) => updateCondition(idx, cIdx, "next_step_number", parseInt(e.target.value))}
                                />
                              </div>

                              <div>
                                <label className="block text-xs font-medium text-gray-700 mb-1">Label:</label>
                                <div className="flex space-x-1">
                                  <input
                                    type="text"
                                    className="block w-full px-2 py-1 border border-gray-300 rounded text-sm"
                                    value={condition.label}
                                    onChange={(e) => updateCondition(idx, cIdx, "label", e.target.value)}
                                    placeholder="Aprovado"
                                  />
                                  <button
                                    type="button"
                                    className="bg-red-500 hover:bg-red-600 text-white px-2 py-1 rounded text-xs transition-colors"
                                    onClick={() => removeCondition(idx, cIdx)}
                                  >
                                    ×
                                  </button>
                                </div>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {step.step_type !== "gateway" && step.step_type !== "end" && (
                    <div className="mb-4">
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Próximo Step (opcional):
                      </label>
                      <input
                        type="number"
                        className="block w-32 px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
                        value={step.metadata?.next_step_number || ""}
                        onChange={(e) =>
                          updateStepMetadata(idx, "next_step_number", e.target.value ? parseInt(e.target.value) : undefined)
                        }
                        placeholder="Número do step"
                      />
                    </div>
                  )}

                  {/* Tipo de fim para end steps */}
                  {step.step_type === "end" && (
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Tipo de Finalização:
                      </label>
                      <select
                        className="block w-48 px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
                        value={step.metadata?.end_type || "success"}
                        onChange={(e) => updateStepMetadata(idx, "end_type", e.target.value)}
                      >
                        <option value="success">✅ Sucesso</option>
                        <option value="rejection">❌ Rejeição</option>
                        <option value="terminate">⏹️ Terminação</option>
                      </select>
                    </div>
                  )}
                </div>
              ))}
            </div>

            {/* Botão salvar */}
            <div className="flex justify-end pt-6 border-t">
              <button
                type="button"
                className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white px-6 py-3 rounded-md font-medium transition-colors"
                onClick={handleSaveWorkflow}
                disabled={submitting || !workflowName.trim() || steps.length === 0}
              >
                {submitting ? (
                  <div className="flex items-center space-x-2">
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                    <span>Salvando...</span>
                  </div>
                ) : (
                    "Salvar Workflow"
                  )}
              </button>
            </div>
          </>
        )}
      </div>

      {/* Form preview (read-only) */}
      {formSchema && (
        <div className="bg-white shadow-sm rounded-lg p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-2">Pré-visualização do Formulário</h3>
          <p className="text-sm text-gray-600 mb-4">{formSchema.description}</p>
          <div className="opacity-70 pointer-events-none border rounded-lg p-4 bg-gray-50">
            <TicketForm form={formSchema} onSubmit={() => { }} />
          </div>
        </div>
      )}

      {/* Resultado */}
      {result && (
        <div className={`rounded-lg p-4 ${result.success ? "bg-green-50 border border-green-200" : "bg-red-50 border border-red-200"}`}>
          {result.success ? (
            <div>
              <div className="flex items-center space-x-2 text-green-800 mb-2">
                <span className="text-lg">✅</span>
                <span className="font-medium">Workflow salvo com sucesso!</span>
              </div>
              <details className="mt-2">
                <summary className="cursor-pointer text-green-700 hover:text-green-800 text-sm">
                  Ver detalhes técnicos
                </summary>
                <pre className="mt-2 text-xs text-green-700 bg-green-100 p-2 rounded overflow-x-auto">
                  {JSON.stringify(result.data, null, 2)}
                </pre>
              </details>
            </div>
          ) : (
              <div className="flex items-center space-x-2 text-red-800">
                <span className="text-lg">❌</span>
                <span className="font-medium">Erro ao salvar workflow. Verifique os dados e tente novamente.</span>
              </div>
            )}
        </div>
      )}

      {/* Validação de integridade do fluxo */}
      {steps.length > 0 && (
        <div className="bg-white shadow-sm rounded-lg p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-4">Validação do Fluxo</h3>
          <FlowValidator steps={steps} />
        </div>
      )}
    </div>
  );
}

// Componente auxiliar para validação do fluxo
function FlowValidator({ steps }: { steps: WorkflowStepInput[] }) {
  const validationIssues = [];

  // Verificações de integridade
  const startSteps = steps.filter(s => s.step_type === "start");
  const endSteps = steps.filter(s => s.step_type === "end");

  if (startSteps.length === 0) {
    validationIssues.push("⚠️ Nenhum step de início encontrado");
  }
  if (startSteps.length > 1) {
    validationIssues.push("⚠️ Múltiplos steps de início encontrados");
  }
  if (endSteps.length === 0) {
    validationIssues.push("⚠️ Nenhum step de fim encontrado");
  }

  // Verificar referências de gateways
  steps.forEach((step, idx) => {
    if (step.step_type === "gateway") {
      if (!step.metadata?.conditions || step.metadata.conditions.length === 0) {
        validationIssues.push(`⚠️ Step ${idx + 1} (${step.name}) é um gateway sem condições`);
      } else {
        step.metadata.conditions.forEach((condition, cIdx) => {
          if (condition.next_step_number > steps.length || condition.next_step_number < 1) {
            validationIssues.push(`⚠️ Step ${idx + 1} tem condição ${cIdx + 1} referenciando step inexistente (${condition.next_step_number})`);
          }
        });
      }
    }

    if (!step.name.trim()) {
      validationIssues.push(`⚠️ Step ${idx + 1} não tem nome`);
    }
    if (!step.required_role.trim()) {
      validationIssues.push(`⚠️ Step ${idx + 1} não tem responsável definido`);
    }
  });

  return (
    <div>
      {validationIssues.length === 0 ? (
        <div className="text-green-700 bg-green-50 border border-green-200 rounded-lg p-3">
          <div className="flex items-center space-x-2">
            <span>✅</span>
            <span className="font-medium">Fluxo válido!</span>
          </div>
          <p className="text-sm mt-1">
            {steps.length} steps configurados. {startSteps.length} início, {endSteps.length} fim(ns), {steps.filter(s => s.step_type === "gateway").length} gateway(s).
          </p>
        </div>
      ) : (
          <div className="text-amber-700 bg-amber-50 border border-amber-200 rounded-lg p-3">
            <div className="flex items-center space-x-2 mb-2">
              <span>⚠️</span>
              <span className="font-medium">Problemas encontrados:</span>
            </div>
            <ul className="text-sm space-y-1 ml-6">
              {validationIssues.map((issue, idx) => (
                <li key={idx}>{issue}</li>
              ))}
            </ul>
          </div>
        )}
    </div>
  );
}