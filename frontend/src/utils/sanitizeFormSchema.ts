//src\utils\sanitizeFormSchema.ts
import { FormDefinition, FormField } from "../types/form";

/**
 * Normaliza um schema de formulário para evitar erros de renderização.
 * Garante que todos os campos tenham id, name, label, type e placeholder.
 */
export function sanitizeFormSchema(def: FormDefinition): FormDefinition {
  const normalizedFields: FormField[] = (def.fields ?? []).map((f, idx) => ({
    ...f,
    id: f.id || `field-${idx}-${Math.random().toString(36).substring(2, 9)}`,
    name: f.name || `unnamed-${idx}`,
    label: f.label ?? `Campo ${idx + 1}`,
    type: f.type || "text",
    placeholder: f.placeholder ?? "",
    order: f.order ?? idx,
    properties: f.properties ?? {},
    options: f.options ?? [],
    required: f.required ?? false,
    validation: f.validation ?? {},
  }));

  return {
    ...def,
    id: def.id || `form-${Math.random().toString(36).substring(2, 9)}`,
    name: def.name || "Formulário sem nome",
    fields: normalizedFields,
  };
}
