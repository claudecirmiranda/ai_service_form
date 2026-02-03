import React, { useState } from "react";
import axios from "axios";

interface FormSubmissionPanelProps {
  ticketId: string; // id do ticket já criado
}

const API_BASE = "http://localhost:8880"; // ajuste se precisar

const FormSubmissionPanel: React.FC<FormSubmissionPanelProps> = ({ ticketId }) => {
  const [formData, setFormData] = useState<{ [key: string]: string }>({});
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  // Atualiza o estado quando o usuário digita
  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  // Submete os dados ao backend
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setMessage(null);

    try {
      const res = await axios.post(`${API_BASE}/tickets/${ticketId}/submit`, {
        data: formData,
        performed_by: "00000000-0000-0000-0000-000000000001", // TODO: substituir pelo usuário logado
      });

      setMessage("Formulário submetido com sucesso ✅");
      console.log("Resposta:", res.data);
    } catch (err: any) {
      console.error(err);
      setMessage("Erro ao submeter formulário ❌");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-4 rounded-xl shadow-md bg-white w-full max-w-lg">
      <h2 className="text-xl font-bold mb-4">Submeter Formulário</h2>

      <form onSubmit={handleSubmit} className="flex flex-col gap-3">
        {/* Exemplo de campos — depois podemos gerar dinamicamente */}
        <input
          type="text"
          name="nome"
          placeholder="Nome"
          className="border rounded p-2"
          onChange={handleChange}
        />
        <input
          type="email"
          name="email"
          placeholder="Email"
          className="border rounded p-2"
          onChange={handleChange}
        />
        <textarea
          name="descricao"
          placeholder="Descrição do chamado"
          className="border rounded p-2"
          onChange={handleChange}
        />

        <button
          type="submit"
          disabled={loading}
          className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
        >
          {loading ? "Enviando..." : "Submeter"}
        </button>
      </form>

      {message && (
        <div className="mt-3 text-sm font-medium">
          {message}
        </div>
      )}
    </div>
  );
};

export default FormSubmissionPanel;
