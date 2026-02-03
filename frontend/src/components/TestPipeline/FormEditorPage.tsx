// src\components\TestPipeline\FormEditorPage.tsx
import { useEffect, useState, useMemo } from "react";
import {
    getForms,
    getFormSchema,
    updateForm

} from "../../services/api";
import { FormDefinition } from "../../types/form";
import FormEditorBuilder from "./FormEditorBuilder"

export default function FormEditorPage({ formId }: { formId: string }) {
    const [forms, setForms] = useState<FormDefinition[]>([]);
    const [formSchema, setFormSchema] = useState<FormDefinition | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [loadingForms, setLoadingForms] = useState(true);
    const [selectedFormId, setSelectedFormId] = useState<string | null>(null);
    const [loadingSave, setLoadingSave] = useState<boolean>(false);
    const [savedForm, setSavedForm] = useState<FormDefinition | null>(null);


    // Carrega a lista de formulários ao montar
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

    // Carrega schema ao selecionar um formulário
    useEffect(() => {
        if (!selectedFormId) return;
        const loadSchema = async () => {
            try {
                const schema = await getFormSchema(selectedFormId);
                setFormSchema(schema);
            } catch (err) {
                console.error("Erro ao carregar schema:", err);
            }
        };
        loadSchema();
    }, [selectedFormId]);


    async function handleSaveChanges() {
        setError(null);
        if (!formSchema || !formSchema.id) {
          setError("Formulário inválido para atualizar.");
          return;
        }
      
        setLoadingSave(true);
        try {
          const updated = await updateForm(formSchema.id, formSchema);
          setSavedForm(updated);
        } catch (err: any) {
          console.error("[AgentFormEditor] updateForm error:", err);
          setError(err?.message ?? "Erro ao atualizar o formulário");
        } finally {
          setLoadingSave(false);
        }
      }


    return (
        <div>
            <h2>Editar Formulário</h2>
            {/* Seleção do form */}

            {loadingForms ? (
                <p>Carregando formulários...</p>
            ) : (
                    <div>
                        <label className="block mb-2 font-medium">Selecione um formulário:</label>
                        <select
                            className="border rounded p-2 w-full"
                            value={selectedFormId || ""}
                            onChange={(e) => setSelectedFormId(e.target.value)}
                        >
                            <option value="">-- Escolha um formulário --</option>
                            {forms.map((f) => (
                                <option key={f.id} value={f.id}>{f.name}</option>
                            ))}
                        </select>
                    </div>
                )}

            {formSchema && (
                <div className="mt-4 border rounded p-4 shadow">
                    <h3 className="font-bold mb-2">{formSchema.name}</h3>
                    <p className="text-sm text-gray-600 mb-4">{formSchema.description}</p>
                    <FormEditorBuilder
                        form={formSchema}
                        onChange={(updated) => setFormSchema(updated)}
                    />
                </div>
            )}

            {loading && <p>Carregando...</p>}
            {error && <p className="text-red-600">{error}</p>}
            {formSchema && (
                <>
                    {/* Renderiza seções e campos editáveis aqui */}
                    {/* Pode usar a mesma lógica de updateField, removeField, reorderFields */}
                    <button onClick={handleSaveChanges} 
                            className="bg-green-600 text-white px-3 py-2 rounded"
                            disabled={!formSchema || loadingSave}
                                    >
                        Salvar Alterações
          </button>
                </>
            )}
        </div>
    );
}
