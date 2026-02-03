"""
Orchestrator Agent - Agente principal que coordena outros agentes
Responsável por receber requests e delegar para agentes especializados
"""

import os
import uuid
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
from langchain.llms import Anthropic
from langchain.schema import HumanMessage, SystemMessage
from langchain.memory import ConversationBufferMemory

# =============================================
# CONFIGURAÇÕES E MODELOS
# =============================================

class AgentType(Enum):
    PROCESS_DESIGNER = "process-designer"
    FORM_BUILDER = "form-builder"
    ORCHESTRATOR = "orchestrator"

class TaskType(Enum):
    CREATE_PROCESS = "create_process"
    CREATE_FORM = "create_form"
    ANALYZE_REQUEST = "analyze_request"
    VALIDATE_FLOW = "validate_flow"

@dataclass
class AgentConfig:
    name: str
    endpoint: str
    capabilities: List[str]
    max_retries: int = 3
    timeout: int = 30

class AgentRequest(BaseModel):
    task_type: TaskType
    user_input: str
    context: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None

class AgentResponse(BaseModel):
    success: bool
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    agent_used: Optional[str] = None
    execution_time: Optional[float] = None

# =============================================
# ORCHESTRATOR AGENT CLASS
# =============================================

class OrchestratorAgent:
    def __init__(self):
        self.anthropic = Anthropic(
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY")
        )
        self.memory = ConversationBufferMemory()
        
        # Configuração dos agentes especializados
        self.agents = {
            AgentType.PROCESS_DESIGNER: AgentConfig(
                name="Process Designer",
                endpoint="http://process-designer:8000",
                capabilities=[
                    "create_bpmn_process",
                    "validate_bpmn",
                    "optimize_process",
                    "generate_process_from_description"
                ]
            ),
            AgentType.FORM_BUILDER: AgentConfig(
                name="Form Builder", 
                endpoint="http://form-builder:8000",
                capabilities=[
                    "create_form_schema",
                    "validate_form",
                    "optimize_form_fields",
                    "generate_form_from_requirements"
                ]
            )
        }
        
        # System prompt para análise e decisão
        self.system_prompt = """
        Você é o Orchestrator Agent, responsável por coordenar agentes especializados em um sistema de chamados BPMN.
        
        Suas responsabilidades:
        1. Analisar requests dos usuários e identificar qual agente especializado deve ser acionado
        2. Extrair contexto e requisitos específicos 
        3. Coordenar múltiplos agentes quando necessário
        4. Validar e consolidar respostas dos agentes
        
        Agentes disponíveis:
        - Process Designer: Cria fluxos BPMN, valida processos, otimiza workflows
        - Form Builder: Cria formulários, valida campos, otimiza UX
        
        Para cada request, determine:
        - Qual(is) agente(s) acionar
        - Ordem de execução se múltiplos agentes
        - Contexto e parâmetros para cada agente
        - Como consolidar as respostas
        
        Responda sempre em formato JSON com esta estrutura:
        {
            "analysis": "análise do request",
            "required_agents": ["agent1", "agent2"],
            "execution_plan": [
                {
                    "agent": "agent_name",
                    "task": "task_description", 
                    "parameters": {},
                    "depends_on": []
                }
            ],
            "expected_output": "descrição do resultado esperado"
        }
        """

    async def analyze_request(self, user_input: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Analisa o request do usuário e determina qual agente acionar
        """
        try:
            # Prepara o prompt com contexto
            context_str = ""
            if context:
                context_str = f"\nContexto adicional: {context}"
            
            prompt = f"""
            Request do usuário: {user_input}
            {context_str}
            
            Analise este request e determine o plano de execução.
            """
            
            messages = [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=prompt)
            ]
            
            response = await self.anthropic.agenerate([messages])
            analysis = response.generations[0][0].text.strip()
            
            # Parse da resposta com fallback robusto
            import json
            import re
            
            try:
                # Tenta encontrar JSON na resposta
                json_match = re.search(r'\{.*\}', analysis, re.DOTALL)
                if json_match:
                    parsed_analysis = json.loads(json_match.group())
                else:
                    raise ValueError("No JSON found")
            except (json.JSONDecodeError, ValueError):
                # Fallback - cria estrutura baseada no input
                agent_needed = "process-designer"
                if any(word in user_input.lower() for word in ["formulário", "form", "campo"]):
                    agent_needed = "form-builder"
                
                parsed_analysis = {
                    "analysis": f"Análise do request: {user_input}",
                    "required_agents": [agent_needed],
                    "execution_plan": [{
                        "agent": agent_needed,
                        "task": user_input,
                        "parameters": context or {},
                        "depends_on": []
                    }],
                    "expected_output": f"Output gerado pelo {agent_needed}"
                }
            
            return parsed_analysis
            
        except Exception as e:
            # Fallback para qualquer erro
            return {
                "analysis": f"Erro na análise: {str(e)}",
                "required_agents": ["process-designer"],
                "execution_plan": [{
                    "agent": "process-designer", 
                    "task": user_input,
                    "parameters": context or {},
                    "depends_on": []
                }],
                "expected_output": "Processo básico"
            }

    async def execute_agent_task(self, agent_type: AgentType, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa uma tarefa em um agente específico
        """
        agent_config = self.agents[agent_type]
        
        try:
            async with httpx.AsyncClient(timeout=agent_config.timeout) as client:
                response = await client.post(
                    f"{agent_config.endpoint}/execute",
                    json={
                        "task": task["task"],
                        "parameters": task.get("parameters", {}),
                        "metadata": {
                            "orchestrator_id": str(uuid.uuid4()),
                            "timestamp": datetime.utcnow().isoformat()
                        }
                    }
                )
                
                if response.status_code == 200:
                    return {
                        "success": True,
                        "result": response.json(),
                        "agent_used": agent_config.name
                    }
                else:
                    return {
                        "success": False,
                        "error": f"Agent {agent_config.name} falhou: {response.text}",
                        "agent_used": agent_config.name
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "error": f"Erro ao executar {agent_config.name}: {str(e)}",
                "agent_used": agent_config.name
            }

    async def orchestrate(self, request: AgentRequest) -> AgentResponse:
        """
        Método principal que orquestra a execução de tarefas
        """
        start_time = datetime.utcnow()
        
        try:
            # 1. Analisa o request
            analysis = await self.analyze_request(
                request.user_input, 
                request.context
            )
            
            # 2. Executa o plano
            results = []
            execution_context = {}
            
            for step in analysis["execution_plan"]:
                # Verifica dependências
                if step.get("depends_on"):
                    for dep in step["depends_on"]:
                        if dep not in execution_context:
                            raise Exception(f"Dependência {dep} não foi satisfeita")
                
                # Determina o agente
                agent_type = AgentType(step["agent"])
                
                # Executa a tarefa
                step_result = await self.execute_agent_task(agent_type, step)
                results.append(step_result)
                
                # Armazena resultado para próximas etapas
                if step_result["success"]:
                    execution_context[step["agent"]] = step_result["result"]
                else:
                    # Se falhou, para a execução
                    break
            
            # 3. Consolida resultados
            final_result = self.consolidate_results(results, analysis)
            
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            return AgentResponse(
                success=True,
                result=final_result,
                agent_used="orchestrator",
                execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            return AgentResponse(
                success=False,
                error=str(e),
                agent_used="orchestrator",
                execution_time=execution_time
            )

    def consolidate_results(self, results: List[Dict], analysis: Dict) -> Dict[str, Any]:
        """
        Consolida os resultados de múltiplos agentes em uma resposta final
        """
        consolidated = {
            "request_analysis": analysis["analysis"],
            "agents_executed": [],
            "outputs": {},
            "success_count": 0,
            "error_count": 0
        }
        
        for result in results:
            agent_name = result.get("agent_used", "unknown")
            consolidated["agents_executed"].append(agent_name)
            
            if result["success"]:
                consolidated["outputs"][agent_name] = result["result"]
                consolidated["success_count"] += 1
            else:
                consolidated["outputs"][agent_name] = {"error": result["error"]}
                consolidated["error_count"] += 1
        
        # Determina se a operação geral foi bem-sucedida
        consolidated["overall_success"] = consolidated["error_count"] == 0
        
        return consolidated

# =============================================
# FASTAPI APPLICATION
# =============================================

app = FastAPI(title="Orchestrator Agent", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instância global do orchestrator
orchestrator = OrchestratorAgent()

@app.post("/orchestrate")
async def orchestrate_request(request: AgentRequest) -> AgentResponse:
    """
    Endpoint principal para orquestração de agentes
    """
    return await orchestrator.orchestrate(request)

@app.get("/agents/status")
async def get_agents_status():
    """
    Verifica status de todos os agentes conectados
    """
    status = {}
    
    for agent_type, config in orchestrator.agents.items():
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(f"{config.endpoint}/health")
                status[agent_type.value] = {
                    "status": "online" if response.status_code == 200 else "error",
                    "endpoint": config.endpoint,
                    "capabilities": config.capabilities
                }
        except:
            status[agent_type.value] = {
                "status": "offline",
                "endpoint": config.endpoint,
                "capabilities": config.capabilities
            }
    
    return status

@app.get("/health")
async def health_check():
    return {"status": "healthy", "agent": "orchestrator", "timestamp": datetime.utcnow()}

# =============================================
# EXEMPLO DE USO
# =============================================

"""
Exemplo de request para o orchestrator:

POST /orchestrate
{
    "task_type": "CREATE_PROCESS",
    "user_input": "Preciso criar um processo para solicitação de férias que passe por aprovação do supervisor e depois do RH",
    "context": {
        "user_id": "uuid-do-usuario",
        "department": "TI"
    },
    "metadata": {
        "urgency": "normal",
        "category": "RH"
    }
}

Resposta esperada:
{
    "success": true,
    "result": {
        "request_analysis": "Usuário quer criar processo de férias com 2 níveis de aprovação",
        "agents_executed": ["Process Designer", "Form Builder"],
        "outputs": {
            "Process Designer": {
                "bpmn_xml": "...",
                "process_id": "uuid",
                "elements": [...]
            },
            "Form Builder": {
                "form_schema": {...},
                "form_id": "uuid"
            }
        },
        "overall_success": true
    },
    "agent_used": "orchestrator",
    "execution_time": 2.5
}
"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)