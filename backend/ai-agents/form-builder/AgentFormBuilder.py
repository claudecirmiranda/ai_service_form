# backend\ai-agents\form-builder\AgentFormBuilder.py
import os
import json
import uuid
import requests
from typing import Dict, Any, List
from datetime import datetime
from fastapi import HTTPException
from dotenv import load_dotenv
from groq import Groq
import os

load_dotenv()

class AgentFormBuilder:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        print("🔑 Chave Groq carregada:", "✅ Encontrada" if self.api_key else "❌ Não encontrada")

        if not self.api_key:
            print("⚠️ GROQ_API não encontrada, usando modo mock")

        # Tentar importar groq
        self.client = None
        try:
            if self.api_key:
                self.client = Groq(api_key=self.api_key)
                print("📚 Cliente Groq inicializado")
        except Exception as e:
            print(f"⚠️ Erro ao inicializar cliente groq: {e}")
            print("📡 Usando fallback HTTP direto")

        # System prompt adaptado para o formato de roles
        self.system_message = {
            "role": "system",
            "content": """Você é o Form Builder Agent, especialista em criar formulários dinâmicos e inteligentes para processos de negócio.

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
            - Não inclua explicações no output, apenas JSON válido"""
        }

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

    async def call_groq_api(self, prompt: str) -> str:
        """
        Chama a API Groq com múltiplos fallbacks
        """
        if not self.api_key:
            print("🤖 Usando resposta mock (API key não configurada)")
            return self.get_mock_response(prompt)

        user_message = {
            "role": "user",
            "content": f"Requisitos do formulário: {prompt}\n\nCrie um formulário completo e funcional baseado nestes requisitos."
        }

        # Método 1: Tentar biblioteca groq
        if self.client:
            try:
                print("📝 Tentativa 1: Usando biblioteca Groq")
                
                chat_completion = self.client.chat.completions.create(
                    messages=[self.system_message, user_message],
                    model="openai/gpt-oss-120b",
                    temperature=0.3,
                    max_tokens=4096
                )
                
                #print(chat_completion.choices[0].message.content)
                
                return chat_completion.choices[0].message.content
                    
            except Exception as e:
                print(f"⚠️ Biblioteca Groq falhou: {e}")

        # Método 2: HTTP direto - Chat Completions API
        try:
            print("📝 Tentativa 2: HTTP direto - Groq API")
            
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.api_key}'
            }
            
            payload = {
                'model': 'openai/gpt-oss-120b',
                'messages': [self.system_message, user_message],
                'temperature': 0.3,
                'max_tokens': 4096
            }
            
            response = requests.post(
                'https://api.groq.com/openai/v1/chat/completions',
                headers=headers,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                print(f"⚠️ Groq API falhou: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"⚠️ HTTP Groq API falhou: {e}")

        # Se tudo falhar, usar mock
        print("⚠️ Todas as tentativas falharam, usando resposta mock")
        return self.get_mock_response(prompt)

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
        print("📨 Enviando prompt para o Groq...")
        print("📋 Prompt:", requirements)

        try:
            # Chama a API com fallbacks
            response_text = await self.call_groq_api(requirements)
            
            print("📥 Resposta recebida do Groq:")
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
                    "source": "Groq",
                    "model": "openai/gpt-oss-120b",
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
            print(f"❌ Erro ao chamar o Groq: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao chamar o modelo: {str(e)}")

    def estimate_completion_time(self, fields: List) -> int:
        """
        Estima tempo de preenchimento do formulário em minutos
        """
        time_per_field = {
            "text": 0.5,
            "textarea": 2,
            "number": 0.3,
            "email": 0.5,
            "date": 0.5,
            "select": 0.3,
            "radio": 0.3,
            "checkbox": 0.2,
            "file": 2
        }
        
        total_time = sum(
            time_per_field.get(field.type if hasattr(field, 'type') else 'text', 1) 
            for field in fields
        )
        
        return max(1, int(total_time))

    def get_capabilities(self) -> Dict[str, Any]:
        """
        Retorna as capacidades do agente
        """
        return {
            "agent": "form-builder",
            "version": "2.0.0",
            "model": "openai/gpt-oss-120b",
            "provider": "Groq",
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
            "supported_field_types": ["text", "textarea", "number", "email", "password", 
                                     "date", "datetime", "select", "radio", "checkbox", 
                                     "file", "phone", "url", "currency"],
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
            
            if not form_schema.get("fields"):
                validation_results["errors"].append("Formulário deve ter pelo menos um campo")
                validation_results["is_valid"] = False
            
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
        
    def gerar_estrutura_formulario(self, prompt_user: str) -> str:
        """
        Gera uma estrutura JSON de formulário com base no prompt fornecido.
        Retorna apenas o conteúdo textual da resposta do modelo.
        """
        chat_completion = self.client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Você é um especialista em Engenharia de Prompts e Modelagem de Formulários via IA.\n\n"
                        "OBJETIVO PRINCIPAL:\n"
                        "Gerar uma estrutura JSON clara e direta que descreva as seções de um formulário e o contexto do processo.\n\n"
                        "ESTRUTURA DE SAÍDA OBRIGATÓRIA:\n"
                        "{\n"
                        "  \"sections\": {\n"
                        "     \"[Nome da seção]\": \"[Descrição resumida da finalidade e conteúdo da seção]\",\n"
                        "     ...\n"
                        "  },\n"
                        "  \"context\": {\n"
                        "     \"category\": \"[Categoria principal do formulário]\",\n"
                        "     \"department\": \"[Departamento responsável]\",\n"
                        "     \"process_type\": \"[Tipo de processo: ex. service_request, incident, approval]\",\n"
                        "     \"requires_approval\": [true|false]\n"
                        "  }\n"
                        "}\n\n"
                        "REGRAS DE FORMATAÇÃO:\n"
                        "- Retorne apenas o JSON, sem explicações adicionais.\n"
                        "- Cada chave em `sections` deve descrever um bloco lógico do formulário.\n"
                        "- As descrições devem indicar claramente os requisitos de cada seção.\n"
                        "- Inclua no contexto os principais metadados do processo BPM.\n"
                        "- Use sempre nomes de seções claros e objetivos.\n\n"
                        "EXEMPLO DE SAÍDA ESPERADA:\n"
                        "{\n"
                        "  \"sections\": {\n"
                        "    \"Solicitante\": \"Requisitos do formulário para coletar dados do solicitante (nome, e-mail, telefone).\",\n"
                        "    \"Informações do chamado\": \"Requisitos para categoria do problema, descrição detalhada e prioridade. Se categoria = financeiro, solicitar número da fatura.\",\n"
                        "    \"Uploads\": \"Campo opcional de upload para anexar prints ou documentos.\",\n"
                        "    \"Time de Suporte\": \"Seção para preencher status, comentário interno e responsável designado.\"\n"
                        "  },\n"
                        "  \"context\": {\n"
                        "    \"category\": \"Atendimento ao Cliente\",\n"
                        "    \"department\": \"Suporte\",\n"
                        "    \"process_type\": \"service_request\",\n"
                        "    \"requires_approval\": false\n"
                        "  }\n"
                        "}\n"
                    )
                },
                {
                    "role": "user",
                    "content": prompt_user
                }
            ]
        )

        # Retorna apenas o conteúdo da resposta do modelo
        return chat_completion.choices[0].message.content        
        
# Funções globais de atalho
def call_groq_api(prompt: str) -> str:
    builder = AgentFormBuilder()
    return builder.call_groq_api(prompt)        

def gerar_estrutura_formulario(prompt_user: str) -> str:
    builder = AgentFormBuilder()
    return builder.gerar_estrutura_formulario(prompt_user)        

