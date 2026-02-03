# backend\ai-agents\form-builder\app.py
"""
Form Builder Agent - API Completa com todas as rotas
"""

import os
import uuid
import json
import requests
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from dotenv import load_dotenv
from FormularioTool import gerar_workflow
from AgentFormBuilder import call_groq_api, gerar_estrutura_formulario

load_dotenv()

# =============================================
# MODELOS E ENUMS
# =============================================

class FieldType(Enum):
    TEXT = "text"
    TEXTAREA = "textarea"
    NUMBER = "number"
    EMAIL = "email"
    PASSWORD = "password"
    DATE = "date"
    DATETIME = "datetime"
    SELECT = "select"
    RADIO = "radio"
    CHECKBOX = "checkbox"
    FILE = "file"
    PHONE = "phone"
    URL = "url"
    CURRENCY = "currency"

class ValidationRule(BaseModel):
    type: str
    value: Optional[Any] = None
    message: Optional[str] = None

class FormField(BaseModel):
    id: str
    name: str
    label: str
    type: FieldType
    placeholder: Optional[str] = None
    default_value: Optional[Any] = None
    options: Optional[List[Dict[str, str]]] = None
    validations: List[ValidationRule] = []
    properties: Dict[str, Any] = {}
    conditional_logic: Optional[Dict[str, Any]] = None
    order: int = 0

class FormSchema(BaseModel):
    id: str
    name: str
    description: str
    fields: List[FormField]
    layout: Dict[str, Any] = {}
    theme: str = "default"
    metadata: Dict[str, Any] = {}

class FormRequest(BaseModel):
    task: str
    parameters: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = None

# =============================================
# FORM BUILDER AGENT CLASS
# =============================================

class FormBuilderAgent:
    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        print("🔑 Chave Anthropic carregada:", "✅ Encontrada" if self.api_key else "❌ Não encontrada")

        if not self.api_key:
            print("⚠️ ANTHROPIC_API_KEY não encontrada, usando modo mock")

        # Tentar importar anthropic, mas ter fallback
        self.client = None
        try:
            import anthropic
            if self.api_key:
                self.client = anthropic.Anthropic(api_key=self.api_key)
                print("📚 Cliente Anthropic inicializado via biblioteca")
        except Exception as e:
            print(f"⚠️ Erro ao inicializar cliente anthropic: {e}")
            print("📡 Usando fallback HTTP direto")

        self.system_prompt = """
        Você é o Form Builder Agent, especialista em criar formulários dinâmicos e inteligentes para processos de negócio.

        Sua missão:
        - Criar formulários claros e intuitivos
        - Considerar uso em fluxos de BPMN, incluindo aprovações, notificações e múltiplos níveis de usuário
        - Garantir usabilidade e validações consistentes
        - Estruturar metadados para integração com processos automatizados

        Tipos de campo suportados:
        - text, textarea, number, email, password
        - date, datetime, select, radio, checkbox
        - file, phone, url, currency

        Validações suportadas:
        - required, minLength, maxLength, pattern
        - min, max (para números e datas)
        - fileTypes (para arquivos)

        Funcionalidades adicionais:
        - Lógica condicional: mostrar/esconder campos com base em valores anteriores
        - Agrupamento em seções (layout com títulos e colunas)
        - Metadados para integração BPM: categoria, departamento, tipo de processo
        - Campos especiais para aprovação (ex: "assinatura", "justificativa", "comentário do aprovador")

        IMPORTANTE:
        - Sempre retorne apenas JSON válido, no seguinte formato:

        {
        "id": "uuid-do-form",
        "name": "Nome do Formulário",
        "description": "Descrição do formulário",
        "fields": [
            {
            "id": "campo_id",
            "name": "campo_name",
            "label": "Label do Campo",
            "type": "text",
            "placeholder": "Texto placeholder",
            "default_value": null,
            "options": null,
            "validations": [
                {
                "type": "required",
                "value": null,
                "message": "Este campo é obrigatório"
                }
            ],
            "properties": {},
            "conditional_logic": {
                "field": "outro_campo",
                "operator": "equals",
                "value": "Sim",
                "action": "show"
            },
            "order": 1
            }
        ],
        "layout": {
            "columns": 2,
            "sections": [
            {
                "id": "sec_informacoes_basicas",
                "title": "Informações Básicas",
                "field_ids": ["name", "email", "phone"]
            }
            ]
        },
        "theme": "default",
        "metadata": {
            "category": "RH",
            "department": "TI",
            "process_type": "approval_process",
            "requires_approval": true,
            "created_at": "2025-09-08T12:00:00Z",
            "ai_generated": true
        }
        }

        Regras:
        - Para campos de seleção (select, radio, checkbox), inclua o array "options":
        "options": [
            {"value": "opcao1", "label": "Opção 1"},
            {"value": "opcao2", "label": "Opção 2"}
        ]
        - Use sempre identificadores consistentes em "id" e "name"
        - Não inclua explicações no output, apenas JSON válido
        """


        # Templates predefinidos
        self.templates = {
            "contact_form": {
                "name": "Formulário de Contato",
                "description": "Formulário básico para captura de contatos",
                "fields": [
                    {
                        "id": "name",
                        "name": "name",
                        "label": "Nome Completo",
                        "type": "text",
                        "placeholder": "Digite seu nome completo",
                        "validations": [{"type": "required", "message": "Nome é obrigatório"}],
                        "order": 1
                    },
                    {
                        "id": "email",
                        "name": "email",
                        "label": "E-mail",
                        "type": "email",
                        "placeholder": "seu@email.com",
                        "validations": [{"type": "required", "message": "E-mail é obrigatório"}],
                        "order": 2
                    },
                    {
                        "id": "message",
                        "name": "message",
                        "label": "Mensagem",
                        "type": "textarea",
                        "placeholder": "Digite sua mensagem...",
                        "properties": {"rows": 4},
                        "validations": [{"type": "required", "message": "Mensagem é obrigatória"}],
                        "order": 3
                    }
                ]
            },
            "employee_evaluation": {
                "name": "Avaliação de Desempenho",
                "description": "Formulário para avaliação de desempenho de funcionários",
                "fields": [
                    {
                        "id": "employee_name",
                        "name": "employee_name",
                        "label": "Nome do Funcionário",
                        "type": "text",
                        "validations": [{"type": "required", "message": "Nome é obrigatório"}],
                        "order": 1
                    },
                    {
                        "id": "department",
                        "name": "department",
                        "label": "Departamento",
                        "type": "select",
                        "options": [
                            {"value": "ti", "label": "TI"},
                            {"value": "rh", "label": "RH"},
                            {"value": "financeiro", "label": "Financeiro"},
                            {"value": "vendas", "label": "Vendas"}
                        ],
                        "validations": [{"type": "required", "message": "Departamento é obrigatório"}],
                        "order": 2
                    },
                    {
                        "id": "period",
                        "name": "period",
                        "label": "Período de Avaliação",
                        "type": "select",
                        "options": [
                            {"value": "q1", "label": "1º Trimestre"},
                            {"value": "q2", "label": "2º Trimestre"},
                            {"value": "q3", "label": "3º Trimestre"},
                            {"value": "q4", "label": "4º Trimestre"}
                        ],
                        "validations": [{"type": "required", "message": "Período é obrigatório"}],
                        "order": 3
                    },
                    {
                        "id": "overall_rating",
                        "name": "overall_rating",
                        "label": "Avaliação Geral",
                        "type": "select",
                        "options": [
                            {"value": "excellent", "label": "Excelente"},
                            {"value": "good", "label": "Bom"},
                            {"value": "average", "label": "Regular"},
                            {"value": "poor", "label": "Insatisfatório"}
                        ],
                        "validations": [{"type": "required", "message": "Avaliação é obrigatória"}],
                        "order": 4
                    },
                    {
                        "id": "comments",
                        "name": "comments",
                        "label": "Comentários",
                        "type": "textarea",
                        "placeholder": "Comentários sobre o desempenho...",
                        "properties": {"rows": 4},
                        "order": 5
                    }
                ]
            },
            "customer_feedback": {
                "name": "Feedback do Cliente",
                "description": "Formulário para coleta de feedback de clientes",
                "fields": [
                    {
                        "id": "customer_name",
                        "name": "customer_name",
                        "label": "Nome do Cliente",
                        "type": "text",
                        "validations": [{"type": "required", "message": "Nome é obrigatório"}],
                        "order": 1
                    },
                    {
                        "id": "email",
                        "name": "email",
                        "label": "E-mail",
                        "type": "email",
                        "validations": [{"type": "required", "message": "E-mail é obrigatório"}],
                        "order": 2
                    },
                    {
                        "id": "service_rating",
                        "name": "service_rating",
                        "label": "Avaliação do Atendimento",
                        "type": "radio",
                        "options": [
                            {"value": "5", "label": "Excelente"},
                            {"value": "4", "label": "Bom"},
                            {"value": "3", "label": "Regular"},
                            {"value": "2", "label": "Ruim"},
                            {"value": "1", "label": "Péssimo"}
                        ],
                        "validations": [{"type": "required", "message": "Avaliação é obrigatória"}],
                        "order": 3
                    },
                    {
                        "id": "feedback",
                        "name": "feedback",
                        "label": "Seu Feedback",
                        "type": "textarea",
                        "placeholder": "Conte-nos sobre sua experiência...",
                        "properties": {"rows": 4},
                        "order": 4
                    }
                ]
            }
        }

    async def call_anthropic_api(self, prompt: str) -> str:
        """
        Chama a API Anthropic com múltiplos fallbacks
        """
        if not self.api_key:
            print("🤖 Usando resposta mock (API key não configurada)")
            return self.get_mock_response(prompt)

        full_prompt = f"""
        Requisitos do formulário: {prompt}
        
        Crie um formulário completo e funcional baseado nestes requisitos.
        """

        # Método 1: Tentar biblioteca anthropic
        if self.client:
            try:
                print("📝 Tentativa 1: Usando biblioteca anthropic")
                
                # Verificar métodos disponíveis
                if hasattr(self.client, 'messages'):
                    message = self.client.messages.create(
                        model="claude-3-haiku-20240307",
                        max_tokens=2048,
                        temperature=0.3,
                        system=self.system_prompt,
                        messages=[{"role": "user", "content": full_prompt}]
                    )
                    return message.content[0].text
                    
                elif hasattr(self.client, 'completions'):
                    prompt_formatted = f"{self.system_prompt}\n\nHuman: {full_prompt}\n\nAssistant:"
                    response = self.client.completions.create(
                        model="claude-3-haiku-20240307",
                        max_tokens_to_sample=2048,
                        temperature=0.3,
                        prompt=prompt_formatted
                    )
                    return response.completion
                    
            except Exception as e:
                print(f"⚠️ Biblioteca anthropic falhou: {e}")

        # Método 2: HTTP direto - Messages API
        try:
            print("📝 Tentativa 2: HTTP direto - Messages API")
            
            headers = {
                'Content-Type': 'application/json',
                'x-api-key': self.api_key,
                'anthropic-version': '2023-06-01'
            }
            
            payload = {
                'model': 'claude-3-haiku-20240307',
                'max_tokens': 2048,
                'temperature': 0.3,
                'system': self.system_prompt,
                'messages': [{'role': 'user', 'content': full_prompt}]
            }
            
            response = requests.post(
                'https://api.anthropic.com/v1/messages',
                headers=headers,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['content'][0]['text']
            else:
                print(f"⚠️ Messages API falhou: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"⚠️ HTTP Messages API falhou: {e}")

        # Se tudo falhar, usar mock
        print("⚠️ Todas as tentativas falharam, usando resposta mock")
        return self.get_mock_response(full_prompt)

    def get_mock_response(self, prompt: str) -> str:
        """
        Resposta mock inteligente baseada no prompt
        """
        prompt_lower = prompt.lower()
        
        # Detectar tipo de formulário baseado no prompt
        if any(word in prompt_lower for word in ["avaliação", "desempenho", "funcionário", "colaborador"]):
            template = self.templates["employee_evaluation"]
        elif any(word in prompt_lower for word in ["feedback", "cliente", "satisfação"]):
            template = self.templates["customer_feedback"]
        elif any(word in prompt_lower for word in ["contato", "fale conosco", "contact"]):
            template = self.templates["contact_form"]
        else:
            # Formulário genérico
            template = {
                "name": "Formulário Personalizado",
                "description": "Formulário gerado automaticamente",
                "fields": [
                    {
                        "id": "nome",
                        "name": "nome",
                        "label": "Nome",
                        "type": "text",
                        "placeholder": "Digite seu nome",
                        "validations": [{"type": "required", "message": "Nome é obrigatório"}],
                        "order": 1
                    },
                    {
                        "id": "email",
                        "name": "email",
                        "label": "E-mail",
                        "type": "email",
                        "placeholder": "seu@email.com",
                        "validations": [{"type": "required", "message": "E-mail é obrigatório"}],
                        "order": 2
                    },
                    {
                        "id": "observacoes",
                        "name": "observacoes",
                        "label": "Observações",
                        "type": "textarea",
                        "placeholder": "Digite suas observações...",
                        "properties": {"rows": 4},
                        "order": 3
                    }
                ]
            }
        
        # Adicionar metadata do template
        template["layout"] = {"columns": 1, "sections": []}
        template["theme"] = "default"
        
        return json.dumps(template, ensure_ascii=False)

    async def create_form_from_requirements(self, requirements: str, context: Dict = None) -> Dict[str, Any]:
        """
        Cria um formulário baseado em requisitos em linguagem natural
        """
        print("📨 Enviando prompt para o modelo...")
        print("📋 Prompt:", requirements)

        try:
            # Chama a API com fallbacks
            response_text = await self.call_anthropic_api(requirements)
            
            print("📥 Resposta recebida do modelo:")
            print(response_text)

            # Logar JSON retornado
            print("RAW RESPONSE SNIPPET:", response_text[:1000])
            print("RAW RESPONSE END:", response_text[-1000:])

            # Parse do JSON retornado
            form_data = json.loads(response_text)

            # Converte campos para objetos FormField
            fields = []
            for field_data in form_data.get("fields", []):
                # Garantir que o tipo seja um FieldType válido
                field_type = field_data.get("type", "text")
                try:
                    field_type_enum = FieldType(field_type)
                except ValueError:
                    field_type_enum = FieldType.TEXT
                    print(f"⚠️ Tipo de campo inválido '{field_type}', usando 'text' como padrão")

                # Criar validações
                validations = []
                for val in field_data.get("validations", []):
                    validations.append(ValidationRule(**val))

                field = FormField(
                    id=field_data.get("id", f"field_{len(fields)}"),
                    name=field_data.get("name", f"field_{len(fields)}"),
                    label=field_data.get("label", "Campo"),
                    type=field_type_enum,
                    placeholder=field_data.get("placeholder"),
                    default_value=field_data.get("default_value"),
                    options=field_data.get("options"),
                    validations=validations,
                    properties=field_data.get("properties", {}),
                    conditional_logic=field_data.get("conditional_logic"),
                    order=field_data.get("order", len(fields) + 1)
                )
                fields.append(field)

            form_schema = FormSchema(
                id=str(uuid.uuid4()),
                name=form_data.get("name", "Formulário Gerado"),
                description=form_data.get("description", "Formulário criado por IA"),
                fields=fields,
                layout=form_data.get("layout", {}),
                theme=form_data.get("theme", "default"),
                metadata={
                    "created_at": datetime.utcnow().isoformat(),
                    "ai_generated": True,
                    "source": "Claude",
                    "context": context or {}
                }
            )

            return {
                "form_schema": form_schema.dict(),
                "submission_config": {
                    "success_message": "Formulário enviado com sucesso!",
                    "redirect_url": None
                },
                "estimated_completion_time": self.estimate_completion_time(fields)
            }

        except json.JSONDecodeError as e:
            print(f"❌ Erro ao fazer parse do JSON: {str(e)}")
            print(f"Resposta recebida: {response_text}")
            raise HTTPException(status_code=500, detail=f"Resposta do modelo não é um JSON válido: {str(e)}")
        
        except Exception as e:
            print(f"❌ Erro ao chamar o modelo: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao chamar o modelo: {str(e)}")

    def estimate_completion_time(self, fields: List[FormField]) -> int:
        """
        Estima tempo de preenchimento do formulário em minutos
        """
        time_per_field = {
            FieldType.TEXT: 0.5,
            FieldType.TEXTAREA: 2,
            FieldType.NUMBER: 0.3,
            FieldType.EMAIL: 0.5,
            FieldType.DATE: 0.5,
            FieldType.SELECT: 0.3,
            FieldType.RADIO: 0.3,
            FieldType.CHECKBOX: 0.2,
            FieldType.FILE: 2
        }
        
        total_time = sum(
            time_per_field.get(field.type, 1) for field in fields
        )
        
        return max(1, int(total_time))

    def get_capabilities(self) -> Dict[str, Any]:
        """
        Retorna as capacidades do agente
        """
        return {
            "agent": "form-builder",
            "version": "1.0.0",
            "capabilities": [
                {
                    "name": "form_generation",
                    "description": "Gerar formulários baseados em linguagem natural",
                    "parameters": ["prompt", "context"]
                },
                {
                    "name": "form_validation",
                    "description": "Validar schemas de formulário",
                    "parameters": ["form_schema"]
                },
                {
                    "name": "form_preview",
                    "description": "Gerar preview HTML de formulários",
                    "parameters": ["form_schema"]
                },
                {
                    "name": "ux_optimization",
                    "description": "Sugerir melhorias de UX",
                    "parameters": ["form_schema"]
                }
            ],
            "supported_field_types": [field_type.value for field_type in FieldType],
            "supported_validations": ["required", "minLength", "maxLength", "pattern", "min", "max", "fileTypes"],
            "templates": list(self.templates.keys())
        }

    def get_templates(self) -> Dict[str, Any]:
        """
        Retorna templates disponíveis
        """
        return self.templates

    def generate_form_preview(self, form_schema: Dict) -> str:
        """
        Gera HTML preview do formulário para visualização
        """
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{form_schema.get('name', 'Formulário')}</title>
            <style>
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    max-width: 800px; 
                    margin: 0 auto; 
                    padding: 20px; 
                    background-color: #f5f5f5;
                }}
                .form-preview {{ 
                    background: white; 
                    padding: 30px; 
                    border-radius: 12px; 
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                }}
                .form-header {{
                    margin-bottom: 30px;
                    text-align: center;
                    border-bottom: 2px solid #e9ecef;
                    padding-bottom: 20px;
                }}
                .form-header h2 {{
                    color: #2c3e50;
                    margin-bottom: 10px;
                }}
                .form-header p {{
                    color: #6c757d;
                    margin: 0;
                }}
                .form-field {{ 
                    margin-bottom: 20px; 
                }}
                label {{ 
                    display: block; 
                    margin-bottom: 8px; 
                    font-weight: 600; 
                    color: #2c3e50;
                }}
                input, select, textarea {{ 
                    width: 100%; 
                    padding: 12px; 
                    border: 2px solid #e9ecef; 
                    border-radius: 8px; 
                    font-size: 14px;
                    transition: border-color 0.3s ease;
                    box-sizing: border-box;
                }}
                input:focus, select:focus, textarea:focus {{
                    outline: none;
                    border-color: #007bff;
                    box-shadow: 0 0 0 3px rgba(0, 123, 255, 0.1);
                }}
                .radio-group {{
                    display: flex;
                    flex-direction: column;
                    gap: 10px;
                    margin-top: 10px;
                }}
                .radio-option {{
                    display: flex;
                    align-items: center;
                    gap: 8px;
                }}
                .radio-option input[type="radio"] {{
                    width: auto;
                    margin: 0;
                }}
                .btn-submit {{ 
                    background: linear-gradient(135deg, #007bff, #0056b3); 
                    color: white; 
                    padding: 15px 30px; 
                    border: none; 
                    border-radius: 8px; 
                    cursor: pointer; 
                    font-size: 16px;
                    font-weight: 600;
                    transition: transform 0.2s ease;
                    display: block;
                    margin: 30px auto 0;
                }}
                .btn-submit:hover {{
                    transform: translateY(-2px);
                    box-shadow: 0 4px 12px rgba(0, 123, 255, 0.3);
                }}
                .required {{ 
                    color: #dc3545; 
                    font-weight: bold;
                }}
                .field-hint {{
                    font-size: 12px;
                    color: #6c757d;
                    margin-top: 4px;
                }}
            </style>
        </head>
        <body>
            <div class="form-preview">
                <div class="form-header">
                    <h2>{form_schema.get('name', 'Formulário')}</h2>
                    <p>{form_schema.get('description', '')}</p>
                </div>
                <form>
        """
        
        for field in sorted(form_schema.get("fields", []), key=lambda x: x.get("order", 0)):
            field_html = self.generate_field_html(field)
            html += f"            {field_html}\n"
        
        html += """
            <button type="submit" class="btn-submit">✓ Enviar Formulário</button>
        </form>
        </div>
        <script>
            // Adicionar interatividade simples
            document.addEventListener('DOMContentLoaded', function() {
                const form = document.querySelector('form');
                form.addEventListener('submit', function(e) {
                    e.preventDefault();
                    alert('Este é apenas um preview. O formulário não será enviado.');
                });
            });
        </script>
    </body>
    </html>
        """
        
        return html

    def generate_field_html(self, field: Dict) -> str:
        """
        Gera HTML para um campo específico
        """
        field_type = field.get("type", "text")
        required = any(v.get("type") == "required" for v in field.get("validations", []))
        required_attr = "required" if required else ""
        required_mark = '<span class="required">*</span>' if required else ""
        
        if field_type in ["text", "email", "number", "date", "phone", "url"]:
            return f"""
            <div class="form-field">
                <label for="{field['id']}">{field['label']} {required_mark}</label>
                <input type="{field_type}" id="{field['id']}" name="{field['name']}" 
                       placeholder="{field.get('placeholder', '')}" {required_attr} />
            </div>"""
            
        elif field_type == "textarea":
            rows = field.get("properties", {}).get("rows", 4)
            return f"""
            <div class="form-field">
                <label for="{field['id']}">{field['label']} {required_mark}</label>
                <textarea id="{field['id']}" name="{field['name']}" rows="{rows}" 
                          placeholder="{field.get('placeholder', '')}" {required_attr}></textarea>
            </div>"""
            
        elif field_type == "select":
            options_html = ""
            for option in field.get("options", []):
                selected = "selected" if option["value"] == field.get("default_value") else ""
                options_html += f'                    <option value="{option["value"]}" {selected}>{option["label"]}</option>\n'
            
            return f"""
            <div class="form-field">
                <label for="{field['id']}">{field['label']} {required_mark}</label>
                <select id="{field['id']}" name="{field['name']}" {required_attr}>
                    <option value="">Selecione uma opção...</option>
    {options_html}                </select>
            </div>"""
            
        elif field_type == "radio":
            options_html = ""
            for i, option in enumerate(field.get("options", [])):
                checked = "checked" if option["value"] == field.get("default_value") else ""
                options_html += f"""
                    <div class="radio-option">
                        <input type="radio" id="{field['id']}_{i}" name="{field['name']}" 
                               value="{option['value']}" {checked} {required_attr} />
                        <label for="{field['id']}_{i}">{option['label']}</label>
                    </div>"""
            
            return f"""
            <div class="form-field">
                <label>{field['label']} {required_mark}</label>
                <div class="radio-group">
    {options_html}
                </div>
            </div>"""
            
        elif field_type == "file":
            accepted = field.get("properties", {}).get("accepted_types", "")
            return f"""
            <div class="form-field">
                <label for="{field['id']}">{field['label']} {required_mark}</label>
                <input type="file" id="{field['id']}" name="{field['name']}" 
                       accept="{accepted}" {required_attr} />
            </div>"""
        
        # Default para tipos não implementados
        return f"""
        <div class="form-field">
            <label for="{field['id']}">{field['label']} {required_mark}</label>
            <input type="text" id="{field['id']}" name="{field['name']}" {required_attr} />
        </div>"""

    async def validate_form_schema(self, form_schema: Dict) -> Dict[str, Any]:
        """
        Valida um schema de formulário
        """
        try:
            validation_results = {
                "is_valid": True,
                "errors": [],
                "warnings": [],
                "suggestions": []
            }
            
            # Validações básicas
            if not form_schema.get("fields"):
                validation_results["errors"].append("Formulário deve ter pelo menos um campo")
                validation_results["is_valid"] = False
            
            # Verifica campos obrigatórios
            required_fields = [f for f in form_schema.get("fields", []) 
                             if any(v.get("type") == "required" for v in f.get("validations", []))]
            
            if not required_fields:
                validation_results["warnings"].append("Formulário não possui campos obrigatórios")
            
            # Verifica duplicatas de nomes
            field_names = [f["name"] for f in form_schema.get("fields", [])]
            if len(field_names) != len(set(field_names)):
                validation_results["errors"].append("Nomes de campos duplicados encontrados")
                validation_results["is_valid"] = False
            
            return validation_results
            
        except Exception as e:
            return {
                "is_valid": False,
                "errors": [f"Erro na validação: {str(e)}"],
                "warnings": [],
                "suggestions": []
            }

    async def optimize_form_ux(self, form_schema: Dict) -> Dict[str, Any]:
        """
        Sugere otimizações de UX para o formulário
        """
        suggestions = []
        
        fields = form_schema.get("fields", [])
        
        # Verifica ordem lógica
        if len(fields) > 5:
            suggestions.append({
                "type": "layout",
                "suggestion": "Considere dividir o formulário em seções ou páginas múltiplas",
                "impact": "medium"
            })
        
        # Verifica campos de arquivo sem validação
        file_fields = [f for f in fields if f.get("type") == "file"]
        for field in file_fields:
            if not field.get("properties", {}).get("accepted_types"):
                suggestions.append({
                    "type": "validation",
                    "suggestion": f"Campo '{field['label']}' deveria especificar tipos de arquivo aceitos",
                    "impact": "high"
                })
        
        return {
            "suggestions": suggestions,
            "ux_score": max(0, 100 - len(suggestions) * 10),
            "estimated_abandonment_rate": min(50, len(suggestions) * 5)
        }

# =============================================
# FASTAPI APPLICATION
# =============================================

app = FastAPI(
    title="Form Builder Agent", 
    version="1.0.0",
    description="API para geração inteligente de formulários usando IA"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instância do agente
form_agent = FormBuilderAgent()

@app.get("/health")
async def health_check():
    """Endpoint de health check"""
    return {
        "status": "healthy", 
        "agent": "form-builder", 
        "timestamp": datetime.utcnow(),
        "api_key_configured": bool(form_agent.api_key)
    }

@app.get("/capabilities")
async def get_capabilities():
    """Retorna as capacidades do agente"""
    return form_agent.get_capabilities()

@app.get("/templates")
async def get_templates():
    """Retorna os templates disponíveis"""
    return form_agent.get_templates()

@app.post("/execute")
async def execute_task(request: dict):
    """
    Executa a geração de formulário via agent com prompts divididos em seções
    """
    try:
        task_sections = request.get("sections", {})
        context = request.get("context", {})

        if not task_sections:
            raise HTTPException(status_code=400, detail="O campo 'sections' é obrigatório.")

        merged_form = {
            "name": "",
            "description": "",
            "fields": [],
            "layout": {"columns": 1, "sections": []},
            "theme": "default"
        }

        field_ids = set()

        # Processa cada seção separadamente
        for section_name, prompt in task_sections.items():
            response_text = await form_agent.call_anthropic_api(prompt)
            try:
                section_json = json.loads(response_text)
            except json.JSONDecodeError:
                raise HTTPException(status_code=500, detail=f"JSON inválido na seção {section_name}")

            # Merge seguro do name e description (usa o primeiro não-vazio)
            if not merged_form["name"] and section_json.get("name"):
                merged_form["name"] = section_json["name"]
            if not merged_form["description"] and section_json.get("description"):
                merged_form["description"] = section_json["description"]

            # Merge de fields
            for f in section_json.get("fields", []):
                if f.get("id") in field_ids:
                    # Evita duplicatas, pode gerar um id novo
                    f["id"] = f"{f['id']}_{len(field_ids)}"
                field_ids.add(f["id"])
                merged_form["fields"].append(f)

            # Merge layout/sections
            merged_form["layout"]["sections"].append({
                "name": section_name,
                "fields": [f["id"] for f in section_json.get("fields", [])]
            })

        return {
            "success": True,
            "form_schema": merged_form,
            "metadata": {
                "sections_processed": list(task_sections.keys())
            }
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/preview")
async def generate_preview(form_schema: dict):
    """
    Gera preview HTML do formulário
    """
    try:
        html_preview = form_agent.generate_form_preview(form_schema)
        
        return {
            "success": True,
            "html": html_preview,
            "form_name": form_schema.get("name", "Formulário")
        }

    except Exception as e:
        print(f"❌ Erro ao gerar preview: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/generate-form-llm")
async def generate_form_llm(request: dict):
    """
    Gera um formulário via LLM com base em um prompt em linguagem natural
    """
    try:
        prompt = request.get("prompt", "")
        context = request.get("context", {})

        if not prompt:
            raise HTTPException(status_code=400, detail="O campo 'prompt' é obrigatório.")

        result = await form_agent.create_form_from_requirements(prompt, context)
        
        return {
            "success": True, 
            "result": result
        }

    except Exception as e:
        print(f"❌ Erro ao gerar formulário: {str(e)}")
        return {
            "success": False, 
            "error": str(e)
        }

@app.post("/validate")
async def validate_form(form_schema: dict):
    """
    Valida um schema de formulário
    """
    try:
        validation_result = await form_agent.validate_form_schema(form_schema)
        return {
            "success": True,
            "validation": validation_result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/optimize")
async def optimize_form(form_schema: dict):
    """
    Sugere otimizações de UX para o formulário
    """
    try:
        optimization_result = await form_agent.optimize_form_ux(form_schema)
        return {
            "success": True,
            "optimization": optimization_result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.get("/template/{template_name}")
async def get_template(template_name: str):
    """
    Retorna um template específico
    """
    templates = form_agent.get_templates()
    if template_name not in templates:
        raise HTTPException(status_code=404, detail="Template não encontrado")
    
    return {
        "success": True,
        "template": templates[template_name]
    }

@app.get("/generate_workflow/{form_id}")
async def get_generate_workflow(form_id: str):
    """
    Retorna o workflow gerado pelo Agent de IA 
    para o formulário específico
    """
    return gerar_workflow(form_id)


@app.post("/createform")
async def execute_task(request: dict):
    """
    Executa a geração de formulário via agent com prompts divididos em seções
    """
    try:
        task_sections = request.get("sections", {})
        context = request.get("context", {})

        if not task_sections:
            raise HTTPException(status_code=400, detail="O campo 'sections' é obrigatório.")

        merged_form = {
            "name": "",
            "description": "",
            "fields": [],
            "layout": {"columns": 1, "sections": []},
            "theme": "default"
        }

        field_ids = set()

        # Processa cada seção separadamente
        for section_name, prompt in task_sections.items():
            response_text = await call_groq_api(prompt)
            try:
                section_json = json.loads(response_text)
            except json.JSONDecodeError:
                raise HTTPException(status_code=500, detail=f"JSON inválido na seção {section_name}")

            # Merge seguro do name e description (usa o primeiro não-vazio)
            if not merged_form["name"] and section_json.get("name"):
                merged_form["name"] = section_json["name"]
            if not merged_form["description"] and section_json.get("description"):
                merged_form["description"] = section_json["description"]

            # Merge de fields
            for f in section_json.get("fields", []):
                if f.get("id") in field_ids:
                    # Evita duplicatas, pode gerar um id novo
                    f["id"] = f"{f['id']}_{len(field_ids)}"
                field_ids.add(f["id"])
                merged_form["fields"].append(f)

            # Merge layout/sections
            merged_form["layout"]["sections"].append({
                "name": section_name,
                "fields": [f["id"] for f in section_json.get("fields", [])]
            })

        return {
            "success": True,
            "form_schema": merged_form,
            "metadata": {
                "sections_processed": list(task_sections.keys())
            }
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/gerar-formulario")
async def gerar_formulario_endpoint(request: dict):
    """
    Endpoint para gerar estrutura de formulário via IA.
    Retorna o JSON puro gerado pela função.
    """
    try:
        prompt = request.get("prompt", "")
        resultado = gerar_estrutura_formulario(prompt)

        # Se a função for assíncrona
        if callable(getattr(resultado, "__await__", None)):
            resultado = await resultado

        # Tenta converter a string retornada em JSON real
        try:
            resultado_json = json.loads(resultado)
            return resultado_json  # ✅ retorna JSON puro
        except json.JSONDecodeError:
            # Se não for JSON válido, limpa o texto e devolve como string
            return json.loads(json.dumps(resultado.strip()))

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)