import React from "react";
import { FormField } from "../../types/form";

interface Props {
  field: FormField;
  value?: any;
  onChange?: (value: any) => void;
  initialValue?: any;
}

const DynamicField: React.FC<Props> = ({ field, value, onChange, initialValue }) => {
  const currentValue = value !== undefined ? value : initialValue;

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    const newValue = e.target.type === "checkbox" 
      ? (e.target as HTMLInputElement).checked 
      : e.target.value;
    
    if (onChange) {
      onChange(newValue);
    }
  };

  const renderField = () => {
    switch (field.type) {
      case "text":
      case "email":
      case "number":
      case "date":
      case "tel":
        return (
          <input
            type={field.type}
            name={field.name}
            placeholder={field.placeholder}
            value={currentValue || ""}
            onChange={handleChange}
            required={field.required}
            className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        );

      case "textarea":
        return (
          <textarea
            name={field.name}
            placeholder={field.placeholder}
            value={currentValue || ""}
            onChange={handleChange}
            required={field.required}
            rows={field.properties?.rows || 4}
            className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        );

      case "select":
      case "dropdown":
        return (
          <select
            name={field.name}
            value={currentValue || ""}
            onChange={handleChange}
            required={field.required}
            className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          >
            <option value="">-- Selecione --</option>
            {field.options?.map((opt, idx) => {
              const optValue = typeof opt === "string" ? opt : opt.value;
              const optLabel = typeof opt === "string" ? opt : opt.label;
              return (
                <option key={idx} value={optValue}>
                  {optLabel}
                </option>
              );
            })}
          </select>
        );

      case "radio":
        return (
          <div className="space-y-2">
            {field.options?.map((opt, idx) => {
              const optValue = typeof opt === "string" ? opt : opt.value;
              const optLabel = typeof opt === "string" ? opt : opt.label;
              return (
                <label key={idx} className="flex items-center space-x-2">
                  <input
                    type="radio"
                    name={field.name}
                    value={optValue}
                    checked={currentValue === optValue}
                    onChange={handleChange}
                    required={field.required}
                    className="focus:ring-2 focus:ring-blue-500"
                  />
                  <span>{optLabel}</span>
                </label>
              );
            })}
          </div>
        );

      case "checkbox":
        if (field.options && field.options.length > 0) {
          // Multiple checkboxes
          return (
            <div className="space-y-2">
              {field.options.map((opt, idx) => {
                const optValue = typeof opt === "string" ? opt : opt.value;
                const optLabel = typeof opt === "string" ? opt : opt.label;
                return (
                  <label key={idx} className="flex items-center space-x-2">
                    <input
                      type="checkbox"
                      name={field.name}
                      value={optValue}
                      checked={Array.isArray(currentValue) && currentValue.includes(optValue)}
                      onChange={(e) => {
                        if (onChange) {
                          const newValue = Array.isArray(currentValue) ? [...currentValue] : [];
                          if (e.target.checked) {
                            newValue.push(optValue);
                          } else {
                            const index = newValue.indexOf(optValue);
                            if (index > -1) newValue.splice(index, 1);
                          }
                          onChange(newValue);
                        }
                      }}
                      className="focus:ring-2 focus:ring-blue-500"
                    />
                    <span>{optLabel}</span>
                  </label>
                );
              })}
            </div>
          );
        } else {
          // Single checkbox
          return (
            <label className="flex items-center space-x-2">
              <input
                type="checkbox"
                name={field.name}
                checked={!!currentValue}
                onChange={handleChange}
                required={field.required}
                className="focus:ring-2 focus:ring-blue-500"
              />
              <span>{field.placeholder || field.label}</span>
            </label>
          );
        }

      default:
        return (
          <input
            type="text"
            name={field.name}
            placeholder={field.placeholder}
            value={currentValue || ""}
            onChange={handleChange}
            required={field.required}
            className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        );
    }
  };

  return (
    <div className="mb-4">
      <label className="block mb-1 font-medium">
        {field.label}
        {field.required && <span className="text-red-500 ml-1">*</span>}
      </label>
      {renderField()}
      {field.placeholder && field.type !== "checkbox" && (
        <p className="text-xs text-gray-500 mt-1">{field.placeholder}</p>
      )}
    </div>
  );
};

export default DynamicField;