//src\components\TestPipeline\AgentFormCreator.tsx
import React, { useState } from "react";
import { executeTask, createForm, formBuilder, promptFormBuilder } from "../../services/api";
import type { FormDefinition } from "../../types/form";
import FormPreview from "../FormPreview";
import { sanitizeFormSchema } from "../..//utils/sanitizeFormSchema";

export default function AgentFormCreator(): JSX.Element {
  // Agora o "task" vira várias seções
  const [sections, setSections] = useState<Record<string, string>>({
    main: "Gerar um formulário para cadastro de incidentes.",
  });

  const [category, setCategory] = useState<string>("RH");
  const [department, setDepartment] = useState<string>("TI");
  const [typeVal, setTypeVal] = useState<string>("approval_process");

  const [agentInput, setAgentInput] = useState<string>("");
  const [expectedAgents, setExpectedAgents] = useState<string[]>([
    "process-designer",
    "form-builder",
  ]);

  const [requiresApproval, setRequiresApproval] = useState<boolean>(false);

  const [loadingExecute, setLoadingExecute] = useState<boolean>(false);
  const [loadingSave, setLoadingSave] = useState<boolean>(false);

  const [agentResponse, setAgentResponse] = useState<any>(null);
  const [formSchema, setFormSchema] = useState<FormDefinition | null>(null);
  const [savedForm, setSavedForm] = useState<FormDefinition | null>(null);
  const [createdBy, setCreatedBy] = useState<string>(
    "25f4f8eb-ff36-4564-9144-3dc2880fb058"
  );
  const [error, setError] = useState<string | null>(null);

  // Funções auxiliares para editar seções dinamicamente
  function updateSection(key: string, value: string) {
    setSections((prev) => ({ ...prev, [key]: value }));
  }

  function addSection() {
    const newKey = `Seção ${Object.keys(sections).length + 1}`;
    setSections((prev) => ({ ...prev, [newKey]: "" }));
  }

  function removeSection(key: string) {
    const newSections = { ...sections };
    delete newSections[key];
    setSections(newSections);
  }

  async function handleExecute() {
    setError(null);
    setAgentResponse(null);
    setFormSchema(null);
    setSavedForm(null);
    setLoadingExecute(true);

    try {
      const payload = {
        sections,
        context: {
          category,
          department,
          type: typeVal,
          expected_agents: expectedAgents,
        },
      };

      const res = await executeTask(payload);
      //const res = await formBuilder(payload);
      setAgentResponse(res);

      if (res.form_schema) {
        // 🔑 Aqui sanitiza antes de guardar no state
        const safeSchema = sanitizeFormSchema(res.form_schema);
        setFormSchema(safeSchema);
      } else {
        setError("Resposta do agent não continha `form_schema`. Confira o JSON retornado.");
      }
    } catch (err: any) {
      console.error("[AgentFormCreator] executeTask error:", err);
      setError(err?.message ?? "Erro ao executar o Agent");
    } finally {
      setLoadingExecute(false);
    }
  }

  async function handleSaveToFormBuilder() {
    setError(null);
    if (!formSchema) {
      setError("Não há schema para salvar. Execute o Agent primeiro.");
      return;
    }
    setLoadingSave(true);
    try {
      const toSave: FormDefinition & { created_by?: string } = {
        ...formSchema,
        created_by: createdBy,
      };
      const created = await createForm(toSave);
      setSavedForm(created);
    } catch (err: any) {
      console.error("[AgentFormCreator] createForm error:", err);
      setError(err?.message ?? "Erro ao persistir o formulário");
    } finally {
      setLoadingSave(false);
    }
  }

  function copyToClipboard(text: string) {
    if (!navigator.clipboard) return;
    navigator.clipboard.writeText(text).catch((e) => {
      console.warn("Falha ao copiar:", e);
    });
  }

  return (
    <div className="space-y-4">

      <div className="mb-4">
        <label className="block mb-1">
          <span className="text-sm font-medium">Prompt</span>
          <textarea
            value={agentInput}
            onChange={(e) => setAgentInput(e.target.value)}
            rows={3}
            className="w-full rounded border p-2"
            placeholder="Digite o prompt para gerar o formulário"
          />
        </label>
        <button
          onClick={handleGenerateFromPrompt}
          className="mt-2 px-4 py-2 bg-indigo-600 text-white rounded disabled:opacity-60"
          disabled={!agentInput.trim() || loadingExecute}
        >
          {loadingExecute ? "Gerando..." : "Gerar Formulário via Prompt"}
        </button>
      </div>

      {/* Dynamic sections */}
      <div>
        <span className="text-sm font-medium">Seções do Prompt</span>
        <div className="space-y-3 mt-2">
          {Object.entries(sections).map(([key, value]) => (
            <div key={key} className="border rounded p-2">
              <div className="flex justify-between items-center mb-1">
                <strong>{key}</strong>
                <button
                  onClick={() => removeSection(key)}
                  className="text-xs text-red-600 hover:underline"
                >
                  Remover
                </button>
              </div>
              <textarea
                value={value}
                onChange={(e) => updateSection(key, e.target.value)}
                rows={3}
                className="w-full rounded border p-2"
              />
            </div>
          ))}
          <button
            onClick={addSection}
            className="px-3 py-2 bg-gray-100 rounded"
          >
            + Adicionar Seção
          </button>
        </div>
      </div>      

      <h2 className="text-lg font-semibold">Gerar Formulário via Agent</h2>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Left column: inputs */}
        <div className="col-span-2 space-y-3">
          {/* Dynamic sections */}
          <div>
            <span className="text-sm font-medium">Seções do Prompt</span>
            <div className="space-y-3 mt-2">
              {Object.entries(sections).map(([key, value]) => (
                <div key={key} className="border rounded p-2">
                  <div className="flex justify-between items-center mb-1">
                    <strong>{key}</strong>
                    <button
                      onClick={() => removeSection(key)}
                      className="text-xs text-red-600 hover:underline"
                    >
                      Remover
                    </button>
                  </div>
                  <textarea
                    value={value}
                    onChange={(e) => updateSection(key, e.target.value)}
                    rows={3}
                    className="w-full rounded border p-2"
                  />
                </div>
              ))}
              <button
                onClick={addSection}
                className="px-3 py-2 bg-gray-100 rounded"
              >
                + Adicionar Seção
              </button>
            </div>
          </div>

          {/* Context inputs */}
          <div className="grid grid-cols-2 gap-3">
            <label className="block">
              <span className="text-sm">Categoria</span>
              <input
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="mt-1 block w-full rounded border p-2"
              />
            </label>
            <label className="block">
              <span className="text-sm">Departamento</span>
              <input
                value={department}
                onChange={(e) => setDepartment(e.target.value)}
                className="mt-1 block w-full rounded border p-2"
              />
            </label>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <label className="block">
              <span className="text-sm">Tipo</span>
              <input
                value={typeVal}
                onChange={(e) => setTypeVal(e.target.value)}
                className="mt-1 block w-full rounded border p-2"
              />
            </label>
            <label className="block flex items-center gap-2 mt-6">
              <input
                type="checkbox"
                checked={requiresApproval}
                onChange={(e) => setRequiresApproval(e.target.checked)}
              />
              <span className="text-sm">Requer Aprovação?</span>
            </label>
          </div>

          <div className="flex gap-2">
            <button
              onClick={handleExecute}
              disabled={loadingExecute}
              className="px-4 py-2 bg-blue-500 text-white rounded disabled:opacity-60"
            >
              {loadingExecute ? "Executando..." : "Gerar Formulário (Agent)"}
            </button>
            <button
              onClick={() => {
                setAgentResponse(null);
                setFormSchema(null);
                setSavedForm(null);
                setError(null);
              }}
              className="px-4 py-2 bg-gray-100 rounded"
            >
              Limpar
            </button>
          </div>

          {error && (
            <div className="text-sm text-red-600 rounded p-2 bg-red-50">
              {error}
            </div>
          )}
        </div>

        {/* Right column: preview & save */}
        <div className="col-span-1 space-y-3">
          {/* Save block */}
          <div className="rounded border p-3 bg-white">
            <label className="block mb-2">
              <span className="text-sm">created_by (UUID)</span>
              <input
                value={createdBy}
                onChange={(e) => setCreatedBy(e.target.value)}
                className="mt-1 block w-full rounded border p-2"
              />
            </label>
            <div className="flex flex-col gap-2">
              <button
                onClick={handleSaveToFormBuilder}
                disabled={!formSchema || loadingSave}
                className="px-3 py-2 bg-green-600 text-white rounded disabled:opacity-60"
              >
                {loadingSave ? "Salvando..." : "Salvar no Form Builder"}
              </button>
              {savedForm && (
                <div className="mt-2 text-sm">
                  <div>
                    <strong>Salvo:</strong> {savedForm.name ?? "(sem nome)"}{" "}
                    <span className="text-xs text-gray-500">
                      ID: {(savedForm as any).id}
                    </span>
                  </div>
                  <div className="mt-2 flex gap-2">
                    <button
                      onClick={() =>
                        copyToClipboard(JSON.stringify(savedForm, null, 2))
                      }
                      className="px-2 py-1 rounded bg-gray-100"
                    >
                      Copiar JSON
                    </button>
                    <button
                      onClick={() =>
                        copyToClipboard((savedForm as any).id ?? "")
                      }
                      className="px-2 py-1 rounded bg-gray-100"
                    >
                      Copiar ID
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Agent Raw Response */}
          <div className="rounded border p-3 bg-white">
            <div className="flex justify-between items-center mb-2">
              <strong className="text-sm">Resposta do Agent</strong>
              <div className="text-xs text-gray-500">Raw</div>
            </div>
            {agentResponse ? (
              <pre className="max-h-64 overflow-auto text-xs bg-gray-50 p-2 rounded">
                {JSON.stringify(agentResponse, null, 2)}
              </pre>
            ) : (
              <div className="text-sm text-gray-500">Nenhuma resposta ainda</div>
            )}
          </div>

          {/* Form Schema Preview */}
          <div className="rounded border p-3 bg-white">
            <strong className="text-sm">Form Schema (preview)</strong>
            {formSchema ? (
              // @ts-ignore
              <FormPreview form={formSchema} />
            ) : (
              <div className="text-sm text-gray-500">Nenhum schema gerado</div>
            )}
          </div>
        </div>
      </div>
    </div>
  );

  async function handleGenerateFromPrompt() {
    if (!agentInput.trim()) return;
  
    setError(null);
    setLoadingExecute(true);
    setAgentResponse(null);
    setFormSchema(null);
  
    try {
      // 1️⃣ Chama o backend para gerar o JSON inicial via prompt
      const promptRes = await promptFormBuilder({ prompt: agentInput });
  
      // Atualiza sections
      if (promptRes.sections) setSections(promptRes.sections);
  
      // Atualiza context
      let payloadContext = {};
      if (promptRes.context) {
        const ctx = promptRes.context;
        if (ctx.category) setCategory(ctx.category);
        if (ctx.department) setDepartment(ctx.department);
        if (ctx.process_type) setTypeVal(ctx.process_type);
        if (typeof ctx.requires_approval === "boolean")
          setRequiresApproval(ctx.requires_approval);
  
        payloadContext = {
          category: ctx.category,
          department: ctx.department,
          type: ctx.process_type,
          expected_agents: expectedAgents,
          requiresApproval: ctx.requires_approval,
        };
      }
  
      // 2️⃣ Monta payload para chamar executeTask
      const payload = {
        sections: promptRes.sections,
        context: payloadContext,
      };

      console.log("Payload: ",payload);
  
      // 3️⃣ Chama executeTask para gerar o formulário final
      const res = await executeTask(payload);
  
      // Atualiza states com o retorno do executeTask
      setAgentResponse(res);
      if (res.form_schema) {
        const safeSchema = sanitizeFormSchema(res.form_schema);
        setFormSchema(safeSchema);
      } else {
        setError("Resposta do agent não continha `form_schema`. Confira o JSON retornado.");
      }
    } catch (err: any) {
      console.error("[AgentFormCreator] promptFormBuilder/executeTask error:", err);
      setError(err?.message ?? "Erro ao gerar formulário via Prompt");
    } finally {
      setLoadingExecute(false);
    }
  }
  
}

