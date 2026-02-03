// src/pages/WorkflowPreviewPage.tsx
import { useEffect, useState } from "react";
import WorkflowFlowPreview from "./WorkflowFlowPreview";
import { generateWorkflow, getForms } from "../../services/api";
import { FormDefinition } from "../../types/form";

export default function WorkflowPreviewPage() {
    const [jsonText, setJsonText] = useState("");
    const [steps, setSteps] = useState<any[]>([]);
    const [error, setError] = useState<string | null>(null);
    const [selectedFormId, setSelectedFormId] = useState<string | null>(null);
    const [forms, setForms] = useState<FormDefinition[]>([]);
    const [loadingForms, setLoadingForms] = useState(true);
    const [loadingWorkflow, setLoadingWorkflow] = useState(false);

    const handleLoadWorkflow = () => {
        try {
            const parsed = JSON.parse(jsonText);
            if (!parsed.steps || !Array.isArray(parsed.steps)) {
                setError('O JSON precisa conter um array "steps".');
                return;
            }

            const transformedSteps = parsed.steps.map((step) => ({
                ...step,
                step_type: step.extra_data?.step_type || "task",
                metadata: {
                    conditions: step.extra_data?.conditions || [],
                    description: step.extra_data?.description,
                    end_type: step.extra_data?.end_type,
                    next_step_number: step.extra_data?.next_step_number,
                },
            }));

            setSteps(transformedSteps);
            setError(null);
        } catch (err: any) {
            setError("JSON inválido: " + err.message);
        }
    };

    // Carregar lista de forms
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

    // Quando selecionar um form, gerar workflow
    useEffect(() => {
        const fetchWorkflow = async () => {
            if (!selectedFormId) return;
            setLoadingWorkflow(true);
            try {
                const workflow = await generateWorkflow(selectedFormId);
                setJsonText(JSON.stringify(workflow, null, 2));
                setError(null);
            } catch (err: any) {
                console.error("Erro ao gerar workflow:", err);
                setError("Erro ao gerar workflow: " + (err.message || "desconhecido"));
            } finally {
                setLoadingWorkflow(false);
            }
        };
        fetchWorkflow();
    }, [selectedFormId]);

    return (
        <div className="p-6 space-y-6">
            <h1 className="text-2xl font-bold">Workflow Preview</h1>

            <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                    Selecione um formulário:
        </label>
                {loadingForms ? (
                    <p>Carregando formulários...</p>
                ) : (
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
                    )}
            </div>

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


            <textarea
                className="w-full h-40 p-3 border rounded-lg font-mono text-sm"
                placeholder="JSON do workflow aparecerá aqui..."
                value={jsonText}
                onChange={(e) => setJsonText(e.target.value)}
            />

            <button
                onClick={handleLoadWorkflow}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
                Carregar Workflow
      </button>

            {error && <div className="text-red-600 font-bold">{error}</div>}

            <div className="mt-6">
                <WorkflowFlowPreview steps={steps} />
            </div>
        </div>
    );
}
