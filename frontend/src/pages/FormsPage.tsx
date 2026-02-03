import React, { useEffect, useState } from "react";
import { useFormBuilder } from "../hooks/useFormBuilder";
import { FormDefinition, FormField } from "../types/form";

const FormsPage: React.FC = () => {
  const { createForm, loadForms } = useFormBuilder();
  const [forms, setForms] = useState<FormDefinition[]>([]);

  const handleCreateForm = async () => {
    const newForm: FormDefinition = {
      id: crypto.randomUUID(),
      name: "Novo Formulário",
      description: "Criado pelo agente",
      created_by: "frontend-user",
      category_id: undefined,
      fields: [
        {
          id: crypto.randomUUID(),
          name: "nome",
          type: "text",
          label: "Nome",
          required: true,
        },
        {
          id: crypto.randomUUID(),
          name: "email",
          type: "email",
          label: "Email",
          required: true,
        },
      ],
    };

    try {
      await createForm(newForm);
      const updated = await loadForms();
      setForms(updated);
    } catch (err) {
      console.error("Erro ao criar formulário:", err);
    }
  };

  useEffect(() => {
    const fetchForms = async () => {
      const data = await loadForms();
      setForms(data);
    };
    fetchForms();
  }, [loadForms]);

  return (
    <div className="p-4">
      <h2 className="text-xl font-bold mb-4">Formulários</h2>
      <button
        onClick={handleCreateForm}
        className="bg-green-600 text-white px-4 py-2 rounded mb-4"
      >
        Criar Novo Formulário
      </button>
      <ul>
        {forms.map((form) => (
          <li key={form.id}>
            {form.name} ({form.id})
          </li>
        ))}
      </ul>
    </div>
  );
};

export default FormsPage;
