from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class FormFieldOption(BaseModel):
    value: str
    label: str

class ConditionalLogic(BaseModel):
    field: str
    operator: str
    value: Any
    action: str

class FormField(BaseModel):
    id: str
    name: str
    type: str
    label: str
    placeholder: Optional[str] = ""
    default_value: Optional[Any] = None
    required: bool = False
    validation: Optional[dict] = {}
    validations: Optional[List[dict]] = []  # Mantém compatibilidade
    order: Optional[int] = 0
    properties: Optional[dict] = {}
    options: Optional[List[Any]] = []
    conditional_logic: Optional[ConditionalLogic] = None

class FormLayoutSection(BaseModel):
    name: str
    fields: List[str]  # IDs dos campos

class FormLayout(BaseModel):
    columns: int
    sections: List[FormLayoutSection]

class FormSchema(BaseModel):
    id: Optional[str] = None
    name: str
    description: Optional[str] = None
    created_by: Optional[str] = None
    category_id: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    fields: List[FormField]
    layout: Optional[FormLayout] = None
    theme: Optional[str] = None
