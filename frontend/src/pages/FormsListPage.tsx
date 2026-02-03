// src/pages/FormsListPage.tsx
import React, { useEffect } from "react";
import { Link } from "react-router-dom";
import { useFormBuilder } from "../hooks/useFormBuilder";

const FormsListPage: React.FC = () => {
  const { forms, loading, error, loadForms } = useFormBuilder();

  useEffect(() => {
    const fetch = async () => {
      console.log("[page] useEffect - carregando formulários");
      const data = await loadForms();
      console.log("[page] useEffect - formulários carregados:", data);
    };
    fetch();
  }, [loadForms]);

  if (loading) return <p>Carregando formulários...</p>;
  if (error) return <p style={{ color: "red" }}>Erro: {error}</p>;
  if (forms.length === 0) return <p>Nenhum formulário encontrado.</p>;

  return (
    <div className="p-4">
      <h2 className="text-xl font-bold mb-4">📋 Lista de Formulários</h2>
      <ul>
        {forms.map((form) => (
          <li key={form.id} className="mb-2">
            <Link to={`/forms/${form.id}`} className="text-blue-600 hover:underline">
              {form.name} (ID: {form.id})
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default FormsListPage;
