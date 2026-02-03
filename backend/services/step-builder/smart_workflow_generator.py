# smart_workflow_generator.py
import json
from typing import Dict, List, Any
from dataclasses import dataclass
from enum import Enum

class ProcessType(Enum):
    APPROVAL = "approval"  # Processos que precisam de aprovação
    SUPPORT = "support"    # Atendimento/suporte
    INTERNAL = "internal"  # Solicitações internas
    HR = "hr"             # Recursos humanos
    FINANCIAL = "financial" # Financeiro
    COMPLIANCE = "compliance" # Conformidade/auditoria

@dataclass
class ProcessContext:
    name: str
    description: str
    fields: List[Dict]
    process_type: ProcessType
    complexity: str  # "simple", "medium", "complex"
    actors: List[str]

@dataclass
class WorkflowStep:
    name: str
    required_role: str
    action_type: str
    step_number: int
    is_gateway: bool = False
    gateway_conditions: Dict = None
    timeout_hours: int = None
    description: str = None

class SmartWorkflowGenerator:
    """
    Gerador inteligente de workflows baseado no contexto do formulário
    """
    
    def __init__(self):
        self.field_analyzers = {
            'date': self._analyze_date_field,
            'select': self._analyze_select_field,
            'textarea': self._analyze_text_field,
            'text': self._analyze_text_field,
            'number': self._analyze_number_field,
            'email': self._analyze_email_field
        }
        
        self.process_templates = {
            ProcessType.APPROVAL: self._generate_approval_workflow,
            ProcessType.SUPPORT: self._generate_support_workflow,
            ProcessType.INTERNAL: self._generate_internal_workflow,
            ProcessType.HR: self._generate_hr_workflow,
            ProcessType.FINANCIAL: self._generate_financial_workflow
        }

    def analyze_form_context(self, form_data: Dict) -> ProcessContext:
        """
        Analisa o formulário e identifica o contexto do processo
        """
        name = form_data.get('name', 'Processo')
        description = form_data.get('description', '')
        fields = form_data.get('fields', [])
        
        # Identificar tipo de processo baseado no nome e campos
        process_type = self._identify_process_type(name, description, fields)
        
        # Determinar complexidade
        complexity = self._determine_complexity(fields)
        
        # Identificar atores envolvidos
        actors = self._identify_actors(process_type, fields)
        
        return ProcessContext(
            name=name,
            description=description,
            fields=fields,
            process_type=process_type,
            complexity=complexity,
            actors=actors
        )

    def generate_intelligent_workflow(self, form_data: Dict) -> List[Dict]:
        """
        Gera workflow inteligente baseado no contexto do formulário
        """
        context = self.analyze_form_context(form_data)
        
        # Usar template específico para o tipo de processo
        if context.process_type in self.process_templates:
            steps = self.process_templates[context.process_type](context)
        else:
            steps = self._generate_generic_workflow(context)
        
        # Converter para formato compatível com FormWorkflowManager
        return self._format_for_react_flow(steps)

    def _identify_process_type(self, name: str, description: str, fields: List[Dict]) -> ProcessType:
        """
        Identifica o tipo de processo baseado no conteúdo
        """
        text_to_analyze = (name + " " + description).lower()
        field_names = " ".join([field.get('name', '') + " " + field.get('label', '') 
                               for field in fields]).lower()
        
        full_text = text_to_analyze + " " + field_names
        
        # Palavras-chave para cada tipo
        keywords = {
            ProcessType.APPROVAL: ['aprovação', 'approval', 'férias', 'licença', 'vacation', 'leave'],
            ProcessType.SUPPORT: ['suporte', 'support', 'problema', 'issue', 'chamado', 'ticket', 'bug'],
            ProcessType.INTERNAL: ['solicitação', 'request', 'mudança', 'change'],
            ProcessType.HR: ['recursos humanos', 'hr', 'funcionário', 'employee', 'avaliação', 'training'],
            ProcessType.FINANCIAL: ['financeiro', 'financial', 'reembolso', 'expense', 'pagamento', 'payment']
        }
        
        # Pontuação por tipo
        scores = {}
        for process_type, words in keywords.items():
            score = sum(1 for word in words if word in full_text)
            scores[process_type] = score
        
        # Retorna o tipo com maior pontuação ou INTERNAL como padrão
        return max(scores, key=scores.get) if max(scores.values()) > 0 else ProcessType.INTERNAL

    def _determine_complexity(self, fields: List[Dict]) -> str:
        """
        Determina a complexidade baseada no número e tipo de campos
        """
        field_count = len(fields)
        complex_fields = sum(1 for field in fields 
                           if field.get('type') in ['select', 'checkbox', 'radio'] 
                           or field.get('conditional_logic') is not None)
        
        if field_count <= 3:
            return "simple"
        elif field_count <= 6 or complex_fields <= 2:
            return "medium"
        else:
            return "complex"

    def _identify_actors(self, process_type: ProcessType, fields: List[Dict]) -> List[str]:
        """
        Identifica atores baseado no tipo de processo
        """
        base_actors = ["Solicitante", "Sistema"]
        
        actor_mapping = {
            ProcessType.APPROVAL: ["Solicitante", "Gestor Direto", "Aprovador", "RH", "Sistema"],
            ProcessType.SUPPORT: ["Usuário", "Atendente", "Técnico", "Supervisor", "Sistema"],
            ProcessType.INTERNAL: ["Solicitante", "Analista", "Aprovador", "Sistema"],
            ProcessType.HR: ["Funcionário", "RH", "Gestor", "Diretor", "Sistema"],
            ProcessType.FINANCIAL: ["Solicitante", "Controller", "Aprovador", "Financeiro", "Sistema"]
        }
        
        return actor_mapping.get(process_type, base_actors)

    # Templates de workflow específicos por tipo
    
    def _generate_approval_workflow(self, context: ProcessContext) -> List[WorkflowStep]:
        """
        Gera workflow de aprovação (férias, licenças, etc.)
        """
        steps = [
            WorkflowStep(
                name="Preenchimento da Solicitação",
                required_role="Solicitante",
                action_type="manual",
                step_number=1,
                description="Usuário preenche formulário com dados da solicitação"
            ),
            WorkflowStep(
                name="Validação de Dados",
                required_role="Sistema",
                action_type="automatic",
                step_number=2,
                is_gateway=True,
                gateway_conditions={"valid": "Dados válidos", "invalid": "Dados inválidos"},
                description="Sistema valida completude e formato dos dados"
            ),
            WorkflowStep(
                name="Análise pelo Gestor",
                required_role="Gestor Direto",
                action_type="manual",
                step_number=3,
                timeout_hours=48,
                is_gateway=True,
                gateway_conditions={"approved": "Aprovado", "rejected": "Rejeitado", "needs_info": "Solicitar mais informações"},
                description="Gestor analisa e decide sobre a solicitação"
            )
        ]
        
        # Adicionar etapas condicionais baseadas na complexidade
        if context.complexity in ["medium", "complex"]:
            steps.append(WorkflowStep(
                name="Aprovação Final",
                required_role="Diretor RH",
                action_type="manual",
                step_number=4,
                timeout_hours=72,
                description="Aprovação final para casos que requerem nível superior"
            ))
        
        steps.extend([
            WorkflowStep(
                name="Processamento",
                required_role="RH",
                action_type="manual",
                step_number=len(steps) + 1,
                description="Processamento da solicitação aprovada"
            ),
            WorkflowStep(
                name="Notificação",
                required_role="Sistema",
                action_type="automatic",
                step_number=len(steps) + 2,
                description="Notificação do resultado para o solicitante"
            )
        ])
        
        return steps

    def _generate_support_workflow(self, context: ProcessContext) -> List[WorkflowStep]:
        """
        Gera workflow de suporte técnico
        """
        return [
            WorkflowStep(
                name="Abertura do Chamado",
                required_role="Usuário",
                action_type="manual",
                step_number=1,
                description="Usuário reporta problema ou solicita suporte"
            ),
            WorkflowStep(
                name="Triagem e Classificação",
                required_role="Atendente",
                action_type="manual",
                step_number=2,
                is_gateway=True,
                gateway_conditions={
                    "low": "Baixa prioridade", 
                    "medium": "Média prioridade", 
                    "high": "Alta prioridade",
                    "critical": "Crítica"
                },
                description="Classificação da prioridade e complexidade"
            ),
            WorkflowStep(
                name="Atendimento Técnico",
                required_role="Técnico",
                action_type="manual",
                step_number=3,
                timeout_hours=24,
                is_gateway=True,
                gateway_conditions={"resolved": "Resolvido", "escalate": "Escalar", "pending": "Aguardando"},
                description="Técnico trabalha na resolução do problema"
            ),
            WorkflowStep(
                name="Validação com Usuário",
                required_role="Usuário",
                action_type="manual",
                step_number=4,
                is_gateway=True,
                gateway_conditions={"satisfied": "Satisfeito", "not_satisfied": "Não satisfeito"},
                description="Usuário confirma se problema foi resolvido"
            ),
            WorkflowStep(
                name="Encerramento",
                required_role="Sistema",
                action_type="automatic",
                step_number=5,
                description="Fechamento automático do chamado"
            )
        ]

    def _generate_internal_workflow(self, context: ProcessContext) -> List[WorkflowStep]:
        """
        Gera workflow genérico interno
        """
        return [
            WorkflowStep(
                name="Solicitação",
                required_role="Solicitante",
                action_type="manual",
                step_number=1,
                description="Criação da solicitação interna"
            ),
            WorkflowStep(
                name="Análise de Conformidade",
                required_role="Sistema",
                action_type="automatic",
                step_number=2,
                is_gateway=True,
                gateway_conditions={"compliant": "Conforme", "non_compliant": "Não conforme"},
                description="Verificação automática de regras e políticas"
            ),
            WorkflowStep(
                name="Processamento",
                required_role="Analista",
                action_type="manual",
                step_number=3,
                timeout_hours=48,
                description="Processamento da solicitação por especialista"
            ),
            WorkflowStep(
                name="Finalização",
                required_role="Sistema",
                action_type="automatic",
                step_number=4,
                description="Conclusão e notificação do processo"
            )
        ]

    def _generate_hr_workflow(self, context: ProcessContext) -> List[WorkflowStep]:
        """
        Gera workflow específico de RH
        """
        return [
            WorkflowStep(
                name="Submissão",
                required_role="Funcionário",
                action_type="manual",
                step_number=1
            ),
            WorkflowStep(
                name="Revisão Inicial",
                required_role="RH",
                action_type="manual",
                step_number=2,
                is_gateway=True,
                gateway_conditions={"approve": "Aprovar", "request_changes": "Solicitar alterações"}
            ),
            WorkflowStep(
                name="Aprovação Gerencial",
                required_role="Gestor",
                action_type="manual",
                step_number=3,
                timeout_hours=72
            ),
            WorkflowStep(
                name="Processamento Final",
                required_role="RH",
                action_type="manual",
                step_number=4
            )
        ]

    def _generate_financial_workflow(self, context: ProcessContext) -> List[WorkflowStep]:
        """
        Gera workflow financeiro
        """
        return [
            WorkflowStep(
                name="Solicitação Financeira",
                required_role="Solicitante",
                action_type="manual",
                step_number=1
            ),
            WorkflowStep(
                name="Validação Orçamentária",
                required_role="Controller",
                action_type="manual",
                step_number=2,
                is_gateway=True,
                gateway_conditions={"within_budget": "Dentro do orçamento", "over_budget": "Acima do orçamento"}
            ),
            WorkflowStep(
                name="Aprovação Financeira",
                required_role="Aprovador",
                action_type="manual",
                step_number=3,
                timeout_hours=48
            ),
            WorkflowStep(
                name="Processamento",
                required_role="Financeiro",
                action_type="manual",
                step_number=4
            )
        ]

    def _generate_generic_workflow(self, context: ProcessContext) -> List[WorkflowStep]:
        """
        Workflow genérico para casos não identificados
        """
        return [
            WorkflowStep(
                name="Início do Processo",
                required_role="Usuário",
                action_type="manual",
                step_number=1
            ),
            WorkflowStep(
                name="Processamento",
                required_role="Responsável",
                action_type="manual",
                step_number=2
            ),
            WorkflowStep(
                name="Finalização",
                required_role="Sistema",
                action_type="automatic",
                step_number=3
            )
        ]

    def _format_for_react_flow(self, steps: List[WorkflowStep]) -> List[Dict]:
        """
        Converte WorkflowSteps para formato compatível com FormWorkflowManager
        """
        formatted_steps = []
        
        for step in steps:
            formatted_step = {
                "name": step.name,
                "required_role": step.required_role,
                "action_type": step.action_type,
                "step_number": step.step_number
            }
            
            # Adicionar campos opcionais se existirem
            if step.timeout_hours:
                formatted_step["timeout_hours"] = step.timeout_hours
            
            if step.description:
                formatted_step["description"] = step.description
                
            if step.is_gateway:
                formatted_step["is_gateway"] = True
                formatted_step["gateway_conditions"] = step.gateway_conditions
            
            formatted_steps.append(formatted_step)
        
        return formatted_steps

    # Método principal para integração
    def generate_workflow_for_form(self, form_id: str, form_data: Dict) -> Dict:
        """
        Método principal para gerar workflow - compatível com sua estrutura atual
        """
        try:
            # Gerar steps inteligentes
            intelligent_steps = self.generate_intelligent_workflow(form_data)
            
            # Analisar contexto para metadata
            context = self.analyze_form_context(form_data)
            
            return {
                "success": True,
                "workflow_name": f"Workflow - {context.name}",
                "process_type": context.process_type.value,
                "complexity": context.complexity,
                "actors": context.actors,
                "steps": intelligent_steps,
                "metadata": {
                    "generated_by": "SmartWorkflowGenerator",
                    "form_id": form_id,
                    "analysis_summary": f"Processo {context.process_type.value} com {len(intelligent_steps)} etapas"
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "fallback_steps": self._get_fallback_steps()
            }

    def _get_fallback_steps(self) -> List[Dict]:
        """
        Steps básicos caso algo dê errado
        """
        return [
            {"name": "Início", "required_role": "Usuário", "action_type": "manual", "step_number": 1},
            {"name": "Processamento", "required_role": "Responsável", "action_type": "manual", "step_number": 2},
            {"name": "Conclusão", "required_role": "Sistema", "action_type": "automatic", "step_number": 3}
        ]

# Exemplo de uso
if __name__ == "__main__":
    # Simulação com dados do seu formulário de férias
    form_data_example = {
        'id': 'form-tso98ca',
        'name': 'Solicitação de Férias',
        'description': 'Formulário para solicitar período de férias',
        'fields': [
            {'name': 'name', 'type': 'text', 'label': 'Nome Completo', 'required': True},
            {'name': 'employee_id', 'type': 'text', 'label': 'Número de Matrícula', 'required': True},
            {'name': 'department', 'type': 'text', 'label': 'Departamento', 'required': True},
            {'name': 'start_date', 'type': 'date', 'label': 'Data de Início', 'required': True},
            {'name': 'end_date', 'type': 'date', 'label': 'Data de Término', 'required': True},
            {'name': 'reason', 'type': 'textarea', 'label': 'Motivo da Solicitação', 'required': True}
        ]
    }
    
    generator = SmartWorkflowGenerator()
    result = generator.generate_workflow_for_form("form-test", form_data_example)
    
    print(json.dumps(result, indent=2, ensure_ascii=False))