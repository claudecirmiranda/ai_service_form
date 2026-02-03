//src\components\TicketForm\TicketForm.tsx
import React, { useState } from "react";
import { FormDefinition, FormField } from "../../types/form";
import DynamicField from "./DynamicField";

interface Props {
  form: FormDefinition;
  onSubmit?: (data: Record<string, any>) => Promise<void> | void;
  initialValues?: Record<string, any>;
}

const TicketForm: React.FC<Props> = ({ form, onSubmit, initialValues = {} }) => {
  const [formData, setFormData] = useState<Record<string, any>>(initialValues);

  const handleFieldChange = (fieldName: string, value: any) => {
    setFormData((prev) => ({
      ...prev,
      [fieldName]: value,
    }));
  };

  const handleFileChange = (fieldName: string, files: FileList | null) => {
    if (!files || files.length === 0) {
      setFormData((prev) => {
        const newData = { ...prev };
        delete newData[fieldName];
        return newData;
      });
      return;
    }

    const field = form.fields.find(f => f.name === fieldName);
    const isMultiple = field?.multiple || false;

    if (isMultiple) {
      setFormData((prev) => ({
        ...prev,
        [fieldName]: Array.from(files),
      }));
    } else {
      setFormData((prev) => ({
        ...prev,
        [fieldName]: files[0],
      }));
    }
  };

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();

    console.log("📤 Dados do formulário antes do submit:", formData);

    try {
      if (onSubmit) {
        await onSubmit(formData);
      } else {
        console.log("Form submit (no onSubmit handler):", formData);
      }
    } catch (err) {
      console.error("❌ Erro no onSubmit do TicketForm:", err);
      throw err;
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {(form.fields || []).map((field: FormField) => {
        if (field.type === "file") {
          return (
            <div key={field.id} className="mb-4">
              <label className="block mb-1 font-medium">
                {field.label}
                {field.required && <span className="text-red-500 ml-1">*</span>}
              </label>
              <input
                type="file"
                name={field.name}
                multiple={field.multiple || false}
                required={field.required || false}
                onChange={(e) => handleFileChange(field.name, e.target.files)}
                className="block w-full text-sm text-gray-900 border border-gray-300 rounded-lg cursor-pointer bg-gray-50 focus:outline-none"
              />
              {field.placeholder && (
                <p className="text-xs text-gray-500 mt-1">{field.placeholder}</p>
              )}
              {formData[field.name] && (
                <div className="mt-2 text-sm text-green-600">
                  ✓ {Array.isArray(formData[field.name]) 
                      ? `${formData[field.name].length} arquivo(s) selecionado(s)`
                      : formData[field.name].name}
                </div>
              )}
            </div>
          );
        }

        return (
          <DynamicField
            key={field.id}
            field={field}
            value={formData[field.name]}
            onChange={(value) => handleFieldChange(field.name, value)}
            initialValue={initialValues[field.name]}
          />
        );
      })}

      <button
        type="submit"
        className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700 transition-colors"
      >
        Enviar Ticket
      </button>
    </form>
  );
};

export default TicketForm;