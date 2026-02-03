// src/hooks/useFormBuilder.ts
import { useState, useCallback } from "react";
import { FormDefinition } from "../types/form";
import * as api from "../services/api";

export function useFormBuilder() {
  const [forms, setForms] = useState<FormDefinition[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

const loadForms = useCallback(async (): Promise<FormDefinition[]> => {
  console.log("[hook] loadForms - iniciando");
  setLoading(true);
  try {
    const data = await api.getForms();
    console.log("[hook] loadForms - dados recebidos:", data);
    setForms(data);
    return data;
  } catch (err: any) {
    console.error("[hook] loadForms - erro:", err);
    setError(err.message || "Erro ao carregar formulários");
    return [];
  } finally {
    setLoading(false);
  }
}, []);

const createForm = useCallback(async (form: FormDefinition): Promise<FormDefinition | null> => {
    setLoading(true);
    console.log("[hook] createForm - criando:", form);
    try {
      const newForm = await api.createForm(form);
      console.log("[hook] createForm - criado:", newForm);
      setForms((prev) => [...prev, newForm]);
      return newForm;
    } catch (err: any) {
      setError(err.message || "Erro ao criar formulário");
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const validateForm = useCallback(async (form: FormDefinition) => {
    const response = await api.executeTask({
      task: "validate",
      parameters: { form },
    });
    return response;
  }, []);

  const optimizeForm = useCallback(async (form: FormDefinition) => {
    const response = await api.executeTask({
      task: "optimize",
      parameters: { form },
    });
    return response;
  }, []);

  const previewForm = useCallback(async (form: FormDefinition) => {
    console.log("[hook] previewForm - gerando preview:", form);
    try {
      const preview = await api.getPreview(form);
      console.log("[hook] previewForm - preview recebido:", preview);
      return preview;
    } catch (err: any) {
      console.error("[hook] previewForm - erro:", err);
      setError(err.message || "Erro ao gerar preview");
      throw err;
    }
  }, []);
  
  return {
    forms,
    loading,
    error,
    loadForms,
    createForm,
    validateForm,
    optimizeForm,
    previewForm,
  };
}
