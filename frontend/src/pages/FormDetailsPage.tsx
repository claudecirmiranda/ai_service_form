// src/pages/FormDetailsPage.tsx
import React, { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { getFormSchema } from "../services/api"; // ✅ novo método no api.ts
import TicketForm from "../components/TicketForm/TicketForm";
import { FormDefinition } from "../types/form";

const FormDetailsPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [form, setForm] = useState<FormDefinition | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;

    const loadForm = async () => {
      try {
        const schema = await getFormSchema(id);
        setForm(schema);
      } catch (err) {
        console.error("Erro ao carregar formulário:", err);
        setForm(null);
      } finally {
        setLoading(false);
      }
    };

    loadForm();
  }, [id]);

  if (loading) return <p className="p-4">Carregando formulário...</p>;
  if (!form) return <p className="p-4">Formulário não encontrado.</p>;

  return (
    <div className="p-4">
      <Link to="/" className="block mb-4 text-blue-600">
        ← Voltar para lista
      </Link>

      <h2 className="text-xl font-bold mb-4">{form.name}</h2>
      <p className="text-gray-600 mb-6">{form.description}</p>

      {/* Renderiza os campos dinamicamente */}
      <TicketForm form={form} />
    </div>
  );
};

export default FormDetailsPage;
