// src\components\TestPipeline\FormEditorBuilder.tsx
import React from "react";
import { FormDefinition, FormField } from "../../types/form";

interface Props {
  form: FormDefinition;
  onChange: (updatedForm: FormDefinition) => void;
}

const fieldTypes = [
  "text",
  "textarea",
  "number",
  "select",
  "checkbox",
  "radio",
  "file",
  "date",
];

export default function FormEditorBuilder({ form, onChange }: Props) {
  // Atualiza campo individual
  const updateField = (index: number, key: keyof FormField, value: any) => {
    const updatedFields = [...form.fields];
    updatedFields[index] = { ...updatedFields[index], [key]: value };
    onChange({ ...form, fields: updatedFields });
  };

  // Remove campo
  const removeField = (index: number) => {
    const updatedFields = form.fields.filter((_, i) => i !== index);
    onChange({ ...form, fields: updatedFields });
  };

  // Adiciona campo novo
  const addField = () => {
    const newField: FormField = {
      id: crypto.randomUUID(),
      name: `campo_${form.fields.length + 1}`,
      label: "Novo Campo",
      type: "text",
      required: false,
    };
    onChange({ ...form, fields: [...form.fields, newField] });
  };

  // Reordena campo
  const moveField = (from: number, to: number) => {
    const updatedFields = [...form.fields];
    const [moved] = updatedFields.splice(from, 1);
    updatedFields.splice(to, 0, moved);
    onChange({ ...form, fields: updatedFields });
  };

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-semibold">Editor de Campos</h3>
        <button
          onClick={addField}
          className="px-3 py-2 bg-blue-500 text-white rounded"
        >
          + Adicionar Campo
        </button>
      </div>

      {form.fields.map((field, index) => (
        <div
          key={field.id}
          className="border rounded-lg p-4 bg-white shadow-sm space-y-2"
        >
          <div className="flex justify-between items-center">
            <strong>{field.label}</strong>
            <div className="flex gap-2">
              {index > 0 && (
                <button
                  onClick={() => moveField(index, index - 1)}
                  className="text-xs text-gray-600 hover:underline"
                >
                  ↑
                </button>
              )}
              {index < form.fields.length - 1 && (
                <button
                  onClick={() => moveField(index, index + 1)}
                  className="text-xs text-gray-600 hover:underline"
                >
                  ↓
                </button>
              )}
              <button
                onClick={() => removeField(index)}
                className="text-xs text-red-600 hover:underline"
              >
                Remover
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-2">
            <label className="text-sm">
              Label:
              <input
                value={field.label}
                onChange={(e) => updateField(index, "label", e.target.value)}
                className="block w-full border rounded p-1"
              />
            </label>
            <label className="text-sm">
              Nome:
              <input
                value={field.name}
                onChange={(e) => updateField(index, "name", e.target.value)}
                className="block w-full border rounded p-1"
              />
            </label>
            <label className="text-sm">
              Tipo:
              <select
                value={field.type}
                onChange={(e) => updateField(index, "type", e.target.value)}
                className="block w-full border rounded p-1"
              >
                {fieldTypes.map((type) => (
                  <option key={type} value={type}>
                    {type}
                  </option>
                ))}
              </select>
            </label>
            <label className="text-sm">
              Placeholder:
              <input
                value={field.placeholder || ""}
                onChange={(e) =>
                  updateField(index, "placeholder", e.target.value)
                }
                className="block w-full border rounded p-1"
              />
            </label>
          </div>

          <label className="flex items-center gap-2 text-sm mt-1">
            <input
              type="checkbox"
              checked={field.required}
              onChange={(e) => updateField(index, "required", e.target.checked)}
            />
            Obrigatório
          </label>
        </div>
      ))}
    </div>
  );
}
