// src/types/form.ts

export interface FormFieldOption {
  value: string;
  label: string;
}

export interface FormFieldValidation {
  type: string;
  value?: any;
  message: string;
}

export interface ConditionalLogic {
  field: string;
  operator: string;
  value: any;
  action: string;
}

export interface FormField {
  id: string;
  name: string;          // corresponde a field_name
  type: string;          // corresponde a field_type
  label: string;         // corresponde a field_label
  placeholder?: string;
  default_value?: any;
  required?: boolean;    // corresponde a is_required
  validations?: FormFieldValidation[]; // ✅ Corrigido: plural + tipagem específica
  validation?: Record<string, any>; // Manter para compatibilidade com backend
  order?: number;        // corresponde a field_order
  properties?: Record<string, any>;
  options?: FormFieldOption[] | string[]; // ✅ Aceita ambos os formatos
  conditional_logic?: ConditionalLogic;
  multiple?: boolean;
}

export interface FormSection {
  name: string;
  fields: string[]; // IDs dos campos
}

export interface FormLayout {
  columns: number;
  sections: FormSection[];
}

export interface FormDefinition {
  id?: string;
  name: string;          // corresponde a Form.name
  description?: string;
  created_by?: string;
  category_id?: string;
  created_at?: string;
  updated_at?: string;
  fields: FormField[];   // corresponde a Form.form_schema
  layout?: FormLayout;   // ✅ Adicionado
  theme?: string;        // ✅ Adicionado
}

// Tipo para compatibilidade com o backend (se necessário)
export interface FormDefinitionBackend extends Omit<FormDefinition, 'validations'> {
  fields: Array<Omit<FormField, 'validations'> & {
    validation?: Record<string, any>;
  }>;
}