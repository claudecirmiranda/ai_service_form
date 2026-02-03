export interface FormFieldOption {
  label: string;
  value: string;
}

export interface FormField {
  id: string;
  name?: string;
  label: string;
  type: string;
  options?: FormFieldOption[];
  validations?: { type: string; message?: string }[];
}

export interface FormSchema {
  id: string;
  name: string;
  description?: string;
  fields: FormField[];
  layout?: any;
  theme?: string;
  created_by?: string;
  metadata?: any;
}
