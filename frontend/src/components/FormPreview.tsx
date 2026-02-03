// src/components/FormPreview.tsx
import React from "react";
import { FormDefinition } from "../types/form";
import DynamicField from "./TicketForm/DynamicField";

interface FormPreviewProps {
  form: FormDefinition;
}

const FormPreview: React.FC<FormPreviewProps> = ({ form }) => {
  return (
    <form
      className="flex flex-col gap-4 mt-4"
      onSubmit={(e) => {
        e.preventDefault();
        console.log("Form submitted!");
      }}
    >
      {form.fields.map((field) => (
        <DynamicField key={field.id} field={field} />
      ))}

      <button
        type="submit"
        className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
      >
        Enviar
      </button>
    </form>
  );
};

export default FormPreview;
