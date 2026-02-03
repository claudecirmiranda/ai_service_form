// src/components/TestPipeline/TicketCreator.tsx
import { useEffect, useState } from "react";
import { getForms, getFormSchema, createTicket, submitTicket, uploadTicketAttachment } from "../../services/api";
import { FormDefinition, FormField } from "../../types/form";
import TicketForm from "../TicketForm/TicketForm";

export default function TicketCreator() {
  const [forms, setForms] = useState<FormDefinition[]>([]);
  const [selectedFormId, setSelectedFormId] = useState<string | null>(null);
  const [formSchema, setFormSchema] = useState<FormDefinition | null>(null);
  const [loadingForms, setLoadingForms] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<any>(null);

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

  // Handler para submissão de ticket
  const handleSubmit = async (data: Record<string, any>) => {
    try {
      setSubmitting(true);

      // 1) Criar ticket
      const newTicket = await createTicket({
        title: data.titulo || "Novo Ticket",
        description: data.descricao || "Sem descrição",
        category_id: "0b206ba5-1783-46d9-9de2-5c1befe9bc8e",
        requester_id: "25f4f8eb-ff36-4564-9144-3dc2880fb058",
        form_id: selectedFormId!,
        priority: data.prioridade || "medium",
        status: "open",
      });

      console.log("Ticket criado:", newTicket);

      // 2) Separar campos file e campos normais
      const fileFields: { key: string; value: File }[] = [];
      const normalFields: Record<string, any> = {};

      for (const [key, value] of Object.entries(data)) {
        if (value instanceof File) {
          fileFields.push({ key, value });
        } else if (Array.isArray(value) && value.every((v) => v instanceof File)) {
          // múltiplos arquivos
          value.forEach((f) => fileFields.push({ key, value: f }));
        } else {
          normalFields[key] = value;
        }
      }

      // 3) Submeter campos normais do formulário
      if (Object.keys(normalFields).length > 0) {
        const submission = await submitTicket(newTicket.id, normalFields);
        console.log("Formulário submetido:", submission);
      }

      // 4) Submeter arquivos individualmente
      for (const f of fileFields) {
        console.log("Upload de arquivo:", f.value.name);
        await uploadTicketAttachment(newTicket.id, f.value, "25f4f8eb-ff36-4564-9144-3dc2880fb058", f.key);
      }

      alert("Ticket criado e formulário submetido com sucesso!");

    } catch (err) {
      console.error("Erro ao criar/submeter ticket:", err);
      alert("Erro ao criar ou submeter ticket");
    } finally {
      setSubmitting(false);
    }
  };


  return (
    <div className="space-y-4">
      <h2 className="text-lg font-semibold">Criar Ticket</h2>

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
          <TicketForm form={formSchema} onSubmit={handleSubmit} />
        </div>
      )}

      {submitting && <p className="text-blue-600">Enviando ticket...</p>}
      {result && (
        <div className={`p-3 rounded mt-3 ${result.success ? "bg-green-100" : "bg-red-100"}`}>
          {result.success ? (
            <pre className="text-sm">{JSON.stringify(result.data, null, 2)}</pre>
          ) : (
              <p>Erro ao criar ticket.</p>
            )}
        </div>
      )}
    </div>
  );
}
