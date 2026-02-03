"""
Process Designer Agent - Agente especializado em criação de processos BPMN
Utiliza IA para converter descrições em linguagem natural para fluxos BPMN
"""

import os
import uuid
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain.llms import Anthropic
from langchain.schema import HumanMessage, SystemMessage
from langchain.prompts import PromptTemplate

# =============================================
# MODELOS E CONFIGURAÇÕES
# =============================================

class ProcessRequest(BaseModel):
    task: str
    parameters: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = None

class BPMNElement(BaseModel):
    id: str
    type: str  # startEvent, endEvent, userTask, serviceTask, exclusiveGateway, etc
    name: str
    properties: Dict[str, Any]
    position: Dict[str, int]  # x, y coordinates

class BPMNProcess(BaseModel):
    id: str
    name: str
    description: str
    elements: List[BPMNElement]
    flows: List[Dict[str, str]]  # source_id -> target_id connections

class ProcessValidationResult(BaseModel):
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    suggestions: List[str]

class ProcessCreationResult(BaseModel):
    process: BPMNProcess
    bpmn_xml: str
    approval_levels: List[Dict[str, Any]]
    metadata: Dict[str, Any]

# =============================================
# PROCESS DESIGNER AGENT CLASS
# =============================================

class ProcessDesignerAgent:
    def __init__(self):
        self.anthropic = Anthropic(
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY")
        )
        
        # Templates de processos comuns
        self.process_templates = {
            "approval_simple": {
                "name": "Aprovação Simples",
                "elements": ["start", "form", "approval", "notification", "end"],
                "description": "Processo básico de aprovação com uma única etapa"
            },
            "approval_multi_level": {
                "name": "Aprovação Multi-Nível", 
                "elements": ["start", "form", "analysis", "l1_approval", "l2_approval", "notification", "end"],
                "description": "Processo de aprovação com múltiplos níveis hierárquicos"
            },
            "request_with_validation": {
                "name": "Solicitação com Validação",
                "elements": ["start", "form", "validation", "gateway", "approval", "notification", "end"],
                "description": "Processo com validação automática antes da aprovação"
            },
            "incident_management": {
                "name": "Gestão de Incidentes",
                "elements": ["start", "categorization", "priority_gateway", "assignment", "resolution", "validation", "closure", "end"],
                "description": "Processo completo de gestão de incidentes de TI"
            },
            "change_request": {
                "name": "Solicitação de Mudança",
                "elements": ["start", "form", "impact_analysis", "cab_approval", "implementation", "testing", "deployment", "closure", "end"],
                "description": "Processo de gestão de mudanças com análise de impacto"
            }
        }
        
        self.system_prompt = """
        Você é o Process Designer Agent, especialista em criar processos BPMN para sistemas de chamados.
        
        Sua expertise inclui:
        - Conversão de descrições em linguagem natural para fluxos BPMN estruturados
        - Identificação de elementos necessários (eventos, tarefas, gateways)
        - Definição de regras de negócio e condições
        - Otimização de fluxos para eficiência
        - Aplicação de melhores práticas BPMN 2.0
        
        Elementos BPMN que você domina:
        - Start Events: início do processo
        - End Events: finalização (sucesso/falha)
        - User Tasks: tarefas humanas (preenchimento, aprovação)
        - Service Tasks: tarefas automáticas (notificações, validações)
        - Exclusive Gateways: decisões baseadas em condições
        - Parallel Gateways: fluxos paralelos
        - Intermediate Events: eventos intermediários (timers, mensagens)
        
        Para cada descrição de processo, você deve:
        1. Identificar os passos principais
        2. Determinar pontos de decisão
        3. Definir responsáveis por cada etapa
        4. Criar regras de roteamento
        5. Estabelecer timeouts e escalações
        6. Gerar estrutura JSON válida para conversão em BPMN XML
        
        Sempre responda em JSON com a estrutura definida e seja preciso na modelagem.
        """

    async def create_process_from_description(self, description: str, context: Dict = None) -> ProcessCreationResult:
        """
        Cria um processo BPMN baseado em descrição em linguagem natural
        """
        try:
            # Prompt específico para criação de processo
            prompt = f"""
            Descrição do processo: {description}
            Contexto adicional: {json.dumps(context or {}, indent=2)}
            
            Analise a descrição e crie um processo BPMN completo e executável.
            
            Considere:
            - Fluxos de aprovação necessários
            - Pontos de decisão e condições
            - Responsáveis por cada tarefa
            - Timeouts e escalações
            - Notificações automáticas
            - Tratamento de exceções
            
            Responda APENAS com um JSON válido seguindo esta estrutura:
            {{
                "process": {{
                    "id": "process_{uuid4()}",
                    "name": "Nome descritivo do processo",
                    "description": "Descrição detalhada do processo",
                    "category": "categoria_identificada (ex: approval, incident, request)"
                }},
                "elements": [
                    {{
                        "id": "start_event",
                        "type": "startEvent",
                        "name": "Início",
                        "properties": {{}},
                        "position": {{"x": 100, "y": 100}}
                    }},
                    {{
                        "id": "form_task",
                        "type": "userTask",
                        "name": "Preencher Formulário",
                        "properties": {{
                            "assignee": "requester",
                            "form_key": "request_form",
                            "documentation": "Formulário de solicitação inicial"
                        }},
                        "position": {{"x": 250, "y": 100}}
                    }},
                    {{
                        "id": "approval_task",
                        "type": "userTask", 
                        "name": "Aprovar Solicitação",
                        "properties": {{
                            "assignee": "supervisor",
                            "timeout_hours": 24,
                            "escalation_assignee": "manager"
                        }},
                        "position": {{"x": 400, "y": 100}}
                    }},
                    {{
                        "id": "end_event",
                        "type": "endEvent",
                        "name": "Fim",
                        "properties": {{}},
                        "position": {{"x": 550, "y": 100}}
                    }}
                ],
                "flows": [
                    {{"source": "start_event", "target": "form_task"}},
                    {{"source": "form_task", "target": "approval_task"}},
                    {{"source": "approval_task", "target": "end_event", "condition": "approved == true"}}
                ],
                "approval_levels": [
                    {{
                        "level": 1,
                        "role": "supervisor", 
                        "timeout_hours": 24,
                        "escalation_role": "manager",
                        "conditions": ["amount <= 1000"]
                    }},
                    {{
                        "level": 2,
                        "role": "manager",
                        "timeout_hours": 48, 
                        "escalation_role": "director",
                        "conditions": ["amount > 1000"]
                    }}
                ]
            }}
            
            Certifique-se de criar um processo completo e funcional baseado na descrição fornecida.
            """
            
            messages = [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=prompt)
            ]
            
            response = await self.anthropic.agenerate([messages])
            result_text = response.generations[0][0].text
            
            # Parse do resultado
            result_json = json.loads(result_text)
            
            # Validação básica da estrutura
            if not all(key in result_json for key in ["process", "elements", "flows"]):
                raise ValueError("Estrutura de resposta inválida")
            
            # Gera ID único se não fornecido
            if not result_json["process"].get("id"):
                result_json["process"]["id"] = f"process_{str(uuid.uuid4())[:8]}"
            
            # Gera XML BPMN a partir dos elementos
            bpmn_xml = self.generate_bpmn_xml(result_json)
            
            # Cria objeto BPMNProcess
            elements = [
                BPMNElement(
                    id=elem["id"],
                    type=elem["type"],
                    name=elem["name"],
                    properties=elem.get("properties", {}),
                    position=elem.get("position", {"x": 100, "y": 100})
                ) for elem in result_json["elements"]
            ]
            
            process = BPMNProcess(
                id=result_json["process"]["id"],
                name=result_json["process"]["name"],
                description=result_json["process"]["description"],
                elements=elements,
                flows=result_json["flows"]
            )
            
            return ProcessCreationResult(
                process=process,
                bpmn_xml=bpmn_xml,
                approval_levels=result_json.get("approval_levels", []),
                metadata={
                    "created_at": datetime.utcnow().isoformat(),
                    "ai_generated": True,
                    "category": result_json["process"].get("category", "general"),
                    "complexity": len(elements)
                }
            )
            
        except json.JSONDecodeError as e:
            raise HTTPException(status_code=500, detail=f"Erro ao parsear resposta da IA: {str(e)}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Erro ao criar processo: {str(e)}")

    def generate_bpmn_xml(self, process_data: Dict) -> str:
        """
        Gera XML BPMN 2.0 válido a partir dos dados do processo
        """
        process_info = process_data["process"]
        elements = process_data["elements"]
        flows = process_data["flows"]
        
        # Header BPMN
        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL"
                  xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"
                  xmlns:dc="http://www.omg.org/spec/DD/20100524/DC"
                  xmlns:di="http://www.omg.org/spec/DD/20100524/DI"
                  xmlns:camunda="http://camunda.org/schema/1.0/bpmn"
                  id="Definitions_1"
                  targetNamespace="http://bpmn.io/schema/bpmn"
                  exporter="Process Designer Agent"
                  exporterVersion="1.0">
  
  <bpmn:process id="{process_info['id']}" name="{process_info['name']}" isExecutable="true">
"""
        
        # Adiciona elementos
        for element in elements:
            elem_id = element["id"]
            elem_name = element["name"]
            elem_props = element.get("properties", {})
            
            if element["type"] == "startEvent":
                xml += f'    <bpmn:startEvent id="{elem_id}" name="{elem_name}" />\n'
                
            elif element["type"] == "endEvent":
                xml += f'    <bpmn:endEvent id="{elem_id}" name="{elem_name}" />\n'
                
            elif element["type"] == "userTask":
                xml += f'    <bpmn:userTask id="{elem_id}" name="{elem_name}"'
                
                # Propriedades específicas de User Task
                if elem_props.get("assignee"):
                    xml += f' camunda:assignee="${{assignee}}"'
                if elem_props.get("form_key"):
                    xml += f' camunda:formKey="{elem_props["form_key"]}"'
                if elem_props.get("timeout_hours"):
                    xml += f' camunda:dueDate="${{now().plusHours({elem_props["timeout_hours"]})}}"'
                    
                xml += '>\n'
                
                # Documentação
                if elem_props.get("documentation"):
                    xml += f'      <bpmn:documentation>{elem_props["documentation"]}</bpmn:documentation>\n'
                
                xml += f'    </bpmn:userTask>\n'
                
            elif element["type"] == "serviceTask":
                xml += f'    <bpmn:serviceTask id="{elem_id}" name="{elem_name}"'
                
                # Configurações de Service Task
                if elem_props.get("implementation"):
                    xml += f' camunda:class="{elem_props["implementation"]}"'
                elif elem_props.get("delegate_expression"):
                    xml += f' camunda:delegateExpression="${{elem_props["delegate_expression"]}}"'
                    
                xml += ' />\n'
                
            elif element["type"] == "exclusiveGateway":
                xml += f'    <bpmn:exclusiveGateway id="{elem_id}" name="{elem_name}" />\n'
                
            elif element["type"] == "parallelGateway":
                xml += f'    <bpmn:parallelGateway id="{elem_id}" name="{elem_name}" />\n'
                
            elif element["type"] == "intermediateThrowEvent":
                xml += f'    <bpmn:intermediateThrowEvent id="{elem_id}" name="{elem_name}" />\n'
                
            elif element["type"] == "intermediateCatchEvent":
                xml += f'    <bpmn:intermediateCatchEvent id="{elem_id}" name="{elem_name}">\n'
                if elem_props.get("timer_duration"):
                    xml += f'      <bpmn:timerEventDefinition>\n'
                    xml += f'        <bpmn:timeDuration>PT{elem_props["timer_duration"]}H</bpmn:timeDuration>\n'
                    xml += f'      </bpmn:timerEventDefinition>\n'
                xml += f'    </bpmn:intermediateCatchEvent>\n'
        
        # Adiciona sequence flows
        for i, flow in enumerate(flows):
            flow_id = f"flow_{i+1}"
            source_id = flow["source"]
            target_id = flow["target"]
            condition = flow.get("condition", "")
            
            xml += f'    <bpmn:sequenceFlow id="{flow_id}" sourceRef="{source_id}" targetRef="{target_id}"'
            
            if condition:
                xml += f' name="{condition}">\n'
                xml += f'      <bpmn:conditionExpression xsi:type="bpmn:tFormalExpression">${{{condition}}}</bpmn:conditionExpression>\n'
                xml += f'    </bpmn:sequenceFlow>\n'
            else:
                xml += ' />\n'
        
        # Fecha o processo
        xml += """  </bpmn:process>
  
  <bpmndi:BPMNDiagram id="BPMNDiagram_1">
    <bpmndi:BPMNPlane id="BPMNPlane_1" bpmnElement="{process_id}">
""".format(process_id=process_info['id'])
        
        # Adiciona informações visuais (posicionamento)
        for element in elements:
            pos = element.get("position", {"x": 100, "y": 100})
            elem_id = element["id"]
            
            # Dimensões por tipo de elemento
            width, height = self.get_element_dimensions(element["type"])
            
            xml += f'      <bpmndi:BPMNShape id="{elem_id}_di" bpmnElement="{elem_id}">\n'
            xml += f'        <dc:Bounds x="{pos["x"]}" y="{pos["y"]}" width="{width}" height="{height}" />\n'
            xml += f'      </bpmndi:BPMNShape>\n'
        
        # Adiciona conexões visuais
        for i, flow in enumerate(flows):
            flow_id = f"flow_{i+1}"
            xml += f'      <bpmndi:BPMNEdge id="{flow_id}_di" bpmnElement="{flow_id}">\n'
            # Waypoints básicos - pode ser melhorado com cálculo automático
            xml += f'        <di:waypoint x="200" y="140" />\n'
            xml += f'        <di:waypoint x="350" y="140" />\n'
            xml += f'      </bpmndi:BPMNEdge>\n'
        
        # Fecha o XML
        xml += """    </bpmndi:BPMNPlane>
  </bpmndi:BPMNDiagram>
</bpmn:definitions>"""
        
        return xml

    def get_element_dimensions(self, element_type: str) -> tuple:
        """
        Retorna as dimensões padrão para cada tipo de elemento BPMN
        """
        dimensions = {
            "startEvent": (36, 36),
            "endEvent": (36, 36),
            "userTask": (100, 80),
            "serviceTask": (100, 80),
            "exclusiveGateway": (50, 50),
            "parallelGateway": (50, 50),
            "intermediateThrowEvent": (36, 36),
            "intermediateCatchEvent": (36, 36)
        }
        return dimensions.get(element_type, (100, 80))

    async def validate_bpmn(self, bpmn_xml: str) -> ProcessValidationResult:
        """
        Valida um XML BPMN para garantir conformidade
        """
        try:
            validation_result = ProcessValidationResult(
                is_valid=True,
                errors=[],
                warnings=[],
                suggestions=[]
            )
            
            # Validações básicas de estrutura XML
            if not bpmn_xml.strip().startswith('<?xml'):
                validation_result.errors.append("XML deve começar com declaração <?xml")
                validation_result.is_valid = False
            
            if "bpmn:definitions" not in bpmn_xml:
                validation_result.errors.append("XML deve conter elemento raiz bpmn:definitions")
                validation_result.is_valid = False
            
            if "bpmn:process" not in bpmn_xml:
                validation_result.errors.append("XML deve conter pelo menos um processo")
                validation_result.is_valid = False
            
            # Validações de elementos BPMN
            if "startEvent" not in bpmn_xml:
                validation_result.errors.append("Processo deve ter pelo menos um Start Event")
                validation_result.is_valid = False
            
            if "endEvent" not in bpmn_xml:
                validation_result.errors.append("Processo deve ter pelo menos um End Event")
                validation_result.is_valid = False
            
            # Validações de conectividade
            start_events = bpmn_xml.count("startEvent")
            end_events = bpmn_xml.count("endEvent")
            
            if start_events > 1:
                validation_result.warnings.append("Múltiplos Start Events detectados")
            
            if end_events == 0:
                validation_result.errors.append("Processo deve ter pelo menos um End Event")
                validation_result.is_valid = False
            
            # Validações de melhores práticas
            if "userTask" not in bpmn_xml and "serviceTask" not in bpmn_xml:
                validation_result.warnings.append("Processo não contém tarefas - pode estar muito simples")
            
            # Sugestões de melhoria
            if "camunda:assignee" not in bpmn_xml and "userTask" in bpmn_xml:
                validation_result.suggestions.append("Considere definir responsáveis para as tarefas humanas")
            
            if "timeout" not in bpmn_xml and "userTask" in bpmn_xml:
                validation_result.suggestions.append("Considere definir timeouts para tarefas críticas")
            
            # Validação de diagrama visual
            if "bpmndi:BPMNDiagram" not in bpmn_xml:
                validation_result.warnings.append("Processo não contém informações de layout visual")
            
            return validation_result
            
        except Exception as e:
            return ProcessValidationResult(
                is_valid=False,
                errors=[f"Erro na validação: {str(e)}"],
                warnings=[],
                suggestions=[]
            )

    async def optimize_process(self, bpmn_xml: str) -> Dict[str, Any]:
        """
        Analisa um processo BPMN e sugere otimizações
        """
        try:
            optimizations = {
                "performance": [],
                "usability": [], 
                "compliance": [],
                "automation": []
            }
            
            # Análise de performance
            if bpmn_xml.count("userTask") > 5:
                optimizations["performance"].append({
                    "type": "complexity_reduction",
                    "description": "Processo tem muitas tarefas manuais - considere automação",
                    "impact": "high"
                })
            
            # Análise de usabilidade
            if "camunda:formKey" not in bpmn_xml and "userTask" in bpmn_xml:
                optimizations["usability"].append({
                    "type": "form_integration",
                    "description": "Adicionar formulários padronizados para tarefas",
                    "impact": "medium"
                })
            
            # Análise de compliance
            if "timeout" not in bpmn_xml:
                optimizations["compliance"].append({
                    "type": "sla_compliance",
                    "description": "Definir timeouts e escalações para garantir SLA",
                    "impact": "high"
                })
            
            # Oportunidades de automação
            if "serviceTask" not in bpmn_xml:
                optimizations["automation"].append({
                    "type": "notification_automation", 
                    "description": "Adicionar notificações automáticas",
                    "impact": "medium"
                })
            
            return {
                "analysis_date": datetime.utcnow().isoformat(),
                "process_complexity": bpmn_xml.count("Task") + bpmn_xml.count("Gateway"),
                "optimization_opportunities": optimizations,
                "overall_score": self.calculate_process_score(bpmn_xml)
            }
            
        except Exception as e:
            return {"error": f"Erro na análise: {str(e)}"}
    
    def calculate_process_score(self, bpmn_xml: str) -> int:
        """
        Calcula um score de qualidade do processo (0-100)
        """
        score = 100
        
        # Penalidades
        if "startEvent" not in bpmn_xml:
            score -= 30
        if "endEvent" not in bpmn_xml:
            score -= 30
        if bpmn_xml.count("userTask") > 8:
            score -= 20  # Muita complexidade
        if "timeout" not in bpmn_xml:
            score -= 15
        if "camunda:assignee" not in bpmn_xml and "userTask" in bpmn_xml:
            score -= 10
        
        return max(0, score)

# =============================================
# FASTAPI APPLICATION
# =============================================

app = FastAPI(
    title="Process Designer Agent", 
    version="1.0.0",
    description="Agente especializado em criação e otimização de processos BPMN"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instância do agente
process_agent = ProcessDesignerAgent()

@app.post("/execute")
async def execute_task(request: ProcessRequest):
    """
    Executa uma tarefa do Process Designer Agent
    """
    try:
        task = request.task.lower()
        
        if "criar processo" in task or "create process" in task:
            result = await process_agent.create_process_from_description(
                request.task, 
                request.parameters
            )
            return {"success": True, "result": result.dict()}
            
        elif "validar" in task or "validate" in task:
            bpmn_xml = request.parameters.get("bpmn_xml", "")
            result = await process_agent.validate_bpmn(bpmn_xml)
            return {"success": True, "result": result.dict()}
            
        elif "otimizar" in task or "optimize" in task:
            bpmn_xml = request.parameters.get("bpmn_xml", "")
            result = await process_agent.optimize_process(bpmn_xml)
            return {"success": True, "result": result}
            
        else:
            return {
                "success": False, 
                "error": f"Tarefa não reconhecida: {request.task}",
                "available_tasks": [
                    "criar processo [descrição]",
                    "validar bpmn_xml",
                    "otimizar bpmn_xml"
                ]
            }
            
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/create-process")
async def create_process(description: str, context: Optional[Dict] = None):
    """
    Endpoint específico para criação de processos
    """
    try:
        result = await process_agent.create_process_from_description(description, context)
        return result.dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/validate-bpmn") 
async def validate_bpmn(bpmn_xml: str):
    """
    Endpoint específico para validação de BPMN
    """
    try:
        result = await process_agent.validate_bpmn(bpmn_xml)
        return result.dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/optimize-process")
async def optimize_process(bpmn_xml: str):
    """
    Endpoint específico para otimização de processos
    """
    try:
        result = await process_agent.optimize_process(bpmn_xml)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/capabilities")
async def get_capabilities():
    """
    Retorna as capacidades do agente
    """
    return {
        "agent": "Process Designer",
        "version": "1.0.0",
        "capabilities": [
            "create_bpmn_process",
            "validate_bpmn", 
            "optimize_process",
            "generate_process_from_description",
            "analyze_process_complexity",
            "suggest_improvements"
        ],
        "supported_elements": [
            "startEvent", "endEvent", 
            "userTask", "serviceTask",
            "exclusiveGateway", "parallelGateway", 
            "intermediateThrowEvent", "intermediateCatchEvent",
            "sequenceFlow", "messageFlow"
        ],
        "integrations": [
            "Camunda BPM",
            "Activiti",
            "jBPM",
            "Generic BPMN 2.0"
        ]
    }

@app.get("/templates")
async def get_process_templates():
    """
    Retorna templates de processos disponíveis
    """
    return {
        "templates": process_agent.process_templates,
        "total": len(process_agent.process_templates),
        "categories": list(set([
            template.get("category", "general") 
            for template in process_agent.process_templates.values()
        ]))
    }

@app.get("/template/{template_id}")
async def get_template_details(template_id: str):
    """
    Retorna detalhes de um template específico
    """
    template = process_agent.process_templates.get(template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template não encontrado")
    return template

@app.get("/health")
async def health_check():
    """
    Endpoint de health check
    """
    return {
        "status": "healthy", 
        "agent": "process-designer", 
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/")
async def root():
    """
    Endpoint raiz com informações básicas
    """
    return {
        "name": "Process Designer Agent",
        "description": "Agente especializado em criação de processos BPMN usando IA",
        "version": "1.0.0",
        "endpoints": {
            "create": "/create-process",
            "validate": "/validate-bpmn", 
            "optimize": "/optimize-process",
            "capabilities": "/capabilities",
            "templates": "/templates",
            "health": "/health"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)    