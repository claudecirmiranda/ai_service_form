from crewai import Agent, Task, Crew
from crewai.tools import BaseTool
from pydantic import Field
import uuid
import json
import psycopg2
from datetime import datetime
from typing import Optional, Dict, Any

# ===== Tool para carregar formulário do banco =====
class FormularioTool(BaseTool):
    name: str = "formulario_banco"
    description: str = (
        "Recebe um ID de formulário e retorna a estrutura JSON completa "
        "do formulário a partir do banco de dados PostgreSQL."
    )

    def _run(self, form_id: str) -> str:
        """Retorna JSON string do formulário"""
        conn = None
        try:
            conn = psycopg2.connect(
                host="192.168.1.10",
                port=5432,
                user="admin",
                password="admin123",
                dbname="ticket_system"
            )
            with conn.cursor() as cur:
                cur.execute("SELECT form_schema, name FROM forms WHERE id = %s;", (form_id,))
                row = cur.fetchone()
                if not row:
                    return json.dumps({"error": f"Formulário {form_id} não encontrado"})
                
                form_schema = row[0]
                form_name = row[1]
                
                if isinstance(form_schema, str):
                    form_schema = json.loads(form_schema)
                
                result = {
                    "form_id": form_id,
                    "form_name": form_name,
                    "form_schema": form_schema
                }
                return json.dumps(result, ensure_ascii=False)
        except Exception as e:
            return json.dumps({"error": f"Erro ao buscar formulário: {str(e)}"})
        finally:
            if conn:
                conn.close()


# ===== Agent para análise do formulário =====
analisador_formulario = Agent(
    role="Analista de Formulários",
    goal="Analisar a estrutura do formulário e identificar campos-chave, validações e atores envolvidos",
    backstory="""
    Você é um especialista em análise de formulários e processos de negócio.
    Sua função é examinar cada campo do formulário e identificar:
    - Campos que requerem validação
    - Campos que geram decisões (gateways)
    - Atores/papéis envolvidos no processo
    - Sequência lógica de aprovações
    """,
    verbose=True,
    allow_delegation=False
)

# ===== Agent para criação do workflow =====
criador_workflow = Agent(
    role="Arquiteto de Workflows",
    goal="Criar a estrutura completa do workflow em formato JSON compatível com React Flow",
    backstory="""
    Você é um arquiteto especializado em desenhar workflows empresariais.
    Você deve criar workflows seguindo estas regras OBRIGATÓRIAS:
    
    1. ESTRUTURA DO WORKFLOW:
       - Sempre iniciar com step_number: 1, step_type: "start"
       - Terminar com step_type: "end" (end_type: "success" ou "rejection")
       - Steps intermediários podem ser: "task" ou "gateway"
    
    2. TIPOS DE STEPS:
       - start: Início do processo (action_type: "manual", required_role: quem inicia)
       - task: Tarefa manual ou automática
       - gateway: Decisão baseada em condições
       - end: Fim do processo
    
    3. GATEWAYS:
       - Sempre incluir "conditions" array no extra_data
       - Cada condição deve ter: field, label, value, operator, next_step_number
       - Operadores: "==", "!=", ">", "<", ">=", "<=", "contains"
    
    4. LOOPS:
       - Para retornar a um step anterior, usar next_step_number no extra_data
    
    5. PAPÉIS (required_role):
       - Funcionário, RH, DP, Gestor, Sistema, etc.
       - "Sistema" para steps automáticos
    
    6. IDs E TIMESTAMPS:
       - Gerar UUIDs únicos para workflow_id e cada step
       - created_at no formato ISO 8601
    
    7. TIMEOUT:
       - Definir timeout_hours para tasks manuais (24, 48, 72h)
       - null para steps automáticos
    
    Retorne APENAS o JSON do workflow, sem texto adicional.
    """,
    verbose=True,
    allow_delegation=True
)

# ===== Tasks =====
task_analisar_formulario = Task(
    description="""
    Analise o formulário usando a tool 'formulario_banco' com o form_id: {form_id}
    
    Identifique:
    1. Nome e propósito do formulário
    2. Campos obrigatórios e opcionais
    3. Campos que geram decisões (select, radio, checkbox)
    4. Validações necessárias
    5. Atores envolvidos (quem preenche, quem aprova, quem valida)
    6. Sequência lógica de aprovações
    
    Retorne um resumo estruturado da análise.
    """,
    expected_output="""
    Resumo estruturado contendo:
    - Nome do formulário
    - Lista de campos-chave
    - Atores identificados
    - Pontos de decisão
    - Sequência de aprovações sugerida
    """,
    agent=analisador_formulario,
    tools=[FormularioTool()]
)

task_criar_workflow = Task(
    description="""
    Com base na análise do formulário, crie o JSON completo do workflow.
    
    O workflow deve seguir este padrão EXATO:
    
    {{
        "id": "uuid-gerado",
        "name": "Nome descritivo do workflow",
        "description": null,
        "form_id": "{form_id}",
        "extra_data": {{}},
        "is_active": true,
        "created_by": null,
        "created_at": "2023-10-15T10:00:00Z",
        "steps": [...]
    }}
    
    REGRAS CRÍTICAS PARA CADA STEP:
    
    1. START (Step 1):
    {{
        "step_number": 1,
        "name": "Início",
        "action_type": "manual",
        "required_role": "Funcionário",
        "timeout_hours": null,
        "extra_data": {{
            "step_type": "start",
            "description": "Descrição"
        }},
        "id": "uuid-gerado",
        "workflow_id": "uuid-do-workflow"
    }}
    
    2. TASK:
    {{
        "step_number": N,
        "name": "Nome da Tarefa",
        "action_type": "manual" OU "automatic",
        "required_role": "Funcionário|RH|Gestor|DP|Sistema",
        "timeout_hours": 24|48|72 (ou null se automatic),
        "extra_data": {{
            "step_type": "task",
            "description": "Descrição",
            "next_step_number": X  // OPCIONAL: usar para loops
        }},
        "id": "uuid-gerado",
        "workflow_id": "uuid-do-workflow"
    }}
    
    3. GATEWAY (MUITO IMPORTANTE):
    {{
        "step_number": N,
        "name": "Pergunta de Decisão?",
        "action_type": "automatic",  // OBRIGATÓRIO
        "required_role": "Sistema",  // OBRIGATÓRIO
        "timeout_hours": null,  // OBRIGATÓRIO
        "extra_data": {{
            "step_type": "gateway",
            "conditions": [
                {{
                    "field": "nome_do_campo",
                    "label": "Opção 1",
                    "value": true,
                    "operator": "==",
                    "next_step_number": X
                }},
                {{
                    "field": "nome_do_campo",
                    "label": "Opção 2",
                    "value": false,
                    "operator": "==",
                    "next_step_number": Y
                }}
            ]
        }},
        "id": "uuid-gerado",
        "workflow_id": "uuid-do-workflow"
    }}
    
    4. END (MUITO IMPORTANTE):
    {{
        "step_number": N,
        "name": "Nome do Fim",
        "action_type": "automatic",  // OBRIGATÓRIO
        "required_role": "Sistema",  // OBRIGATÓRIO
        "timeout_hours": null,  // OBRIGATÓRIO
        "extra_data": {{
            "step_type": "end",
            "end_type": "success" OU "rejection",  // OBRIGATÓRIO
            "description": "Descrição"
        }},
        "id": "uuid-gerado",
        "workflow_id": "uuid-do-workflow"
    }}
    
    FLUXO COMPLETO OBRIGATÓRIO:
    - Deve haver PELO MENOS um caminho que leva a end_type: "success"
    - Deve haver PELO MENOS um caminho que leva a end_type: "rejection"
    - TODOS os steps devem estar conectados
    - Gateways SEMPRE apontam para steps válidos
    
    PARA LOOPS DE CORREÇÃO:
    - Use next_step_number em tasks para voltar a steps anteriores
    - Exemplo: Correção (step 4) → next_step_number: 2 (volta para Validação)
    
    Retorne APENAS o JSON válido, sem markdown, sem explicações.
    """,
    expected_output="JSON completo e válido do workflow, pronto para ser usado no React Flow",
    agent=criador_workflow,
    context=[task_analisar_formulario]
)

# ===== Função de correção automática do workflow =====
def corrigir_workflow_automaticamente(workflow_json: dict) -> dict:
    """
    Corrige automaticamente problemas comuns no workflow gerado pela IA
    
    Args:
        workflow_json: JSON do workflow com possíveis erros
        
    Returns:
        dict: Workflow corrigido
    """
    if not isinstance(workflow_json, dict) or 'steps' not in workflow_json:
        return workflow_json
    
    steps = workflow_json['steps']
    correcoes = []
    
    for step in steps:
        step_type = step.get('extra_data', {}).get('step_type')
        step_num = step['step_number']
        
        # Correção 1: Gateways devem ser automáticos
        if step_type == 'gateway':
            if step.get('action_type') != 'automatic':
                step['action_type'] = 'automatic'
                correcoes.append(f"Step {step_num}: action_type corrigido para 'automatic'")
            
            if step.get('required_role') != 'Sistema':
                step['required_role'] = 'Sistema'
                correcoes.append(f"Step {step_num}: required_role corrigido para 'Sistema'")
        
        # Correção 2: End steps devem ter end_type
        if step_type == 'end':
            if 'end_type' not in step.get('extra_data', {}):
                # Tentar inferir pelo nome ou descrição
                nome_lower = step['name'].lower()
                desc_lower = step.get('extra_data', {}).get('description', '').lower()
                
                if any(palavra in nome_lower or palavra in desc_lower 
                       for palavra in ['sucesso', 'aprovad', 'concluíd', 'finalizado com sucesso']):
                    step['extra_data']['end_type'] = 'success'
                    correcoes.append(f"Step {step_num}: end_type definido como 'success'")
                elif any(palavra in nome_lower or palavra in desc_lower 
                         for palavra in ['rejeita', 'negad', 'recusad', 'cancelad', 'finalizado com rejeição']):
                    step['extra_data']['end_type'] = 'rejection'
                    correcoes.append(f"Step {step_num}: end_type definido como 'rejection'")
                else:
                    # Default: último step é success, outros são rejection
                    max_step = max(s['step_number'] for s in steps)
                    if step_num == max_step:
                        step['extra_data']['end_type'] = 'success'
                        correcoes.append(f"Step {step_num}: end_type definido como 'success' (último step)")
                    else:
                        step['extra_data']['end_type'] = 'rejection'
                        correcoes.append(f"Step {step_num}: end_type definido como 'rejection' (padrão)")
            
            # End steps devem ser automáticos
            if step.get('action_type') != 'automatic':
                step['action_type'] = 'automatic'
                correcoes.append(f"Step {step_num}: action_type corrigido para 'automatic'")
            
            if step.get('required_role') != 'Sistema':
                step['required_role'] = 'Sistema'
                correcoes.append(f"Step {step_num}: required_role corrigido para 'Sistema'")
        
        # Correção 3: Garantir que conditions têm todos os campos
        if step_type == 'gateway' and 'conditions' in step.get('extra_data', {}):
            conditions = step['extra_data']['conditions']
            for i, cond in enumerate(conditions):
                if 'field' not in cond or not cond['field']:
                    cond['field'] = f"campo_decisao_{step_num}"
                    correcoes.append(f"Step {step_num}, condição {i+1}: campo 'field' adicionado")
                
                if 'operator' not in cond:
                    cond['operator'] = '=='
                    correcoes.append(f"Step {step_num}, condição {i+1}: operador '==' adicionado")
    
    # Correção 4: Verificar se Step 8 está conectado ao Step 10
    step_8 = next((s for s in steps if s['step_number'] == 8), None)
    if step_8 and step_8.get('extra_data', {}).get('step_type') == 'task':
        if 'next_step_number' not in step_8.get('extra_data', {}):
            # Verificar se existe step 10
            step_10 = next((s for s in steps if s['step_number'] == 10), None)
            if step_10:
                step_8['extra_data']['next_step_number'] = 10
                correcoes.append(f"Step 8: next_step_number definido como 10")
    
    if correcoes:
        print(f"\n🔧 CORREÇÕES AUTOMÁTICAS APLICADAS ({len(correcoes)}):")
        for corr in correcoes:
            print(f"   ✓ {corr}")
    
    return workflow_json


# ===== Função de validação do workflow =====
def validar_workflow(workflow_json: dict) -> tuple[bool, list[str]]:
    """
    Valida se o workflow está completo e bem estruturado
    
    Args:
        workflow_json: JSON do workflow
        
    Returns:
        tuple: (is_valid, lista_de_erros)
    """
    erros = []
    warnings = []
    
    if not isinstance(workflow_json, dict):
        return False, ["Workflow não é um dicionário válido"]
    
    # Validar campos obrigatórios
    campos_obrigatorios = ['id', 'name', 'form_id', 'steps']
    for campo in campos_obrigatorios:
        if campo not in workflow_json:
            erros.append(f"Campo obrigatório ausente: {campo}")
    
    if 'steps' not in workflow_json or not workflow_json['steps']:
        return False, erros + ["Workflow não possui steps"]
    
    steps = workflow_json['steps']
    step_numbers = [s['step_number'] for s in steps]
    max_step = max(step_numbers)
    
    # Validar step inicial
    if 1 not in step_numbers:
        erros.append("Falta step_number 1 (início)")
    else:
        step_1 = next(s for s in steps if s['step_number'] == 1)
        if step_1.get('extra_data', {}).get('step_type') != 'start':
            erros.append("Step 1 deve ter step_type: 'start'")
    
    # Validar steps finais
    end_steps = [s for s in steps if s.get('extra_data', {}).get('step_type') == 'end']
    if not end_steps:
        erros.append("Falta pelo menos um step com step_type: 'end'")
    else:
        # Verificar end_type nos ends
        for end_step in end_steps:
            if 'end_type' not in end_step.get('extra_data', {}):
                erros.append(f"Step {end_step['step_number']} ({end_step['name']}) é 'end' mas não tem 'end_type'")
            
            # Validar que ends são automáticos
            if end_step.get('action_type') != 'automatic':
                erros.append(f"End step {end_step['step_number']} deve ter action_type: 'automatic'")
            if end_step.get('required_role') != 'Sistema':
                erros.append(f"End step {end_step['step_number']} deve ter required_role: 'Sistema'")
        
        # Verificar se há pelo menos um success e um rejection
        end_types = [s.get('extra_data', {}).get('end_type') for s in end_steps]
        if 'success' not in end_types:
            erros.append("Falta pelo menos um end com end_type: 'success'")
        if 'rejection' not in end_types:
            erros.append("Falta pelo menos um end com end_type: 'rejection'")
    
    # Validar gateways
    gateways = [s for s in steps if s.get('extra_data', {}).get('step_type') == 'gateway']
    for gw in gateways:
        if 'conditions' not in gw.get('extra_data', {}):
            erros.append(f"Gateway {gw['step_number']} ({gw['name']}) não tem 'conditions'")
        else:
            conditions = gw['extra_data']['conditions']
            if len(conditions) < 2:
                warnings.append(f"Gateway {gw['step_number']} tem apenas {len(conditions)} condição(ões)")
            
            for cond in conditions:
                next_step = cond.get('next_step_number')
                if not next_step:
                    erros.append(f"Gateway {gw['step_number']}, condição '{cond.get('label')}' sem next_step_number")
                elif next_step not in step_numbers:
                    erros.append(f"Gateway {gw['step_number']} aponta para step inexistente: {next_step}")
        
        # Validar que gateways são automáticos
        if gw.get('action_type') != 'automatic':
            erros.append(f"Gateway {gw['step_number']} deve ter action_type: 'automatic'")
        if gw.get('required_role') != 'Sistema':
            erros.append(f"Gateway {gw['step_number']} deve ter required_role: 'Sistema'")
    
    # Mapear conexões e detectar loops
    conexoes = {}  # step_number -> [próximos steps]
    loops_detectados = []
    
    for step in steps:
        step_num = step['step_number']
        step_type = step.get('extra_data', {}).get('step_type')
        proximos = []
        
        if step_type == 'end':
            conexoes[step_num] = []
            continue
        
        if step_type == 'gateway':
            conditions = step.get('extra_data', {}).get('conditions', [])
            for cond in conditions:
                next_step = cond.get('next_step_number')
                if next_step:
                    proximos.append(next_step)
        else:
            # Task ou start
            next_step_explicit = step.get('extra_data', {}).get('next_step_number')
            if next_step_explicit:
                proximos.append(next_step_explicit)
                # Detectar loop (volta para trás)
                if next_step_explicit < step_num:
                    loops_detectados.append({
                        'from': step_num,
                        'to': next_step_explicit,
                        'nome': step['name']
                    })
            else:
                # Próximo sequencial
                if step_num + 1 in step_numbers:
                    proximos.append(step_num + 1)
        
        conexoes[step_num] = proximos
    
    # Informar sobre loops (não é erro, é informação)
    if loops_detectados:
        print(f"\n🔄 Loops detectados ({len(loops_detectados)}):")
        for loop in loops_detectados:
            print(f"   ↩️  Step {loop['from']} ({loop['nome']}) → volta para Step {loop['to']}")
    
    # Validar que todos os steps (exceto ends) levam a algum lugar
    for step in steps:
        step_type = step.get('extra_data', {}).get('step_type')
        step_num = step['step_number']
        
        if step_type == 'end':
            continue
        
        if step_num not in conexoes or not conexoes[step_num]:
            erros.append(f"Step {step_num} ({step['name']}) não está conectado a nenhum próximo step")
    
    # Análise de alcançabilidade (todos os caminhos levam a um end?)
    def pode_alcancar_end(step_num, visitados=None):
        if visitados is None:
            visitados = set()
        
        if step_num in visitados:
            # Loop infinito sem saída
            return False
        
        visitados.add(step_num)
        
        step = next((s for s in steps if s['step_number'] == step_num), None)
        if not step:
            return False
        
        step_type = step.get('extra_data', {}).get('step_type')
        if step_type == 'end':
            return True
        
        proximos = conexoes.get(step_num, [])
        if not proximos:
            return False
        
        # Pelo menos um caminho deve levar a um end
        return any(pode_alcancar_end(prox, visitados.copy()) for prox in proximos)
    
    steps_sem_saida = []
    for step_num in step_numbers:
        step = next(s for s in steps if s['step_number'] == step_num)
        step_type = step.get('extra_data', {}).get('step_type')
        if step_type != 'end':
            if not pode_alcancar_end(step_num):
                steps_sem_saida.append(f"Step {step_num} ({step['name']})")
    
    if steps_sem_saida:
        erros.append(f"Steps sem caminho para END: {', '.join(steps_sem_saida)}")
    
    # Mostrar warnings se houver
    if warnings:
        print(f"\n⚠️  Avisos ({len(warnings)}):")
        for warning in warnings:
            print(f"   ⚡ {warning}")
    
    return len(erros) == 0, erros


# ===== Função para visualizar fluxo do workflow =====
def visualizar_fluxo(workflow_json: dict):
    """
    Mostra uma representação visual do fluxo do workflow no console
    """
    if 'steps' not in workflow_json:
        print("❌ Workflow inválido")
        return
    
    steps = workflow_json['steps']
    print(f"\n📊 FLUXO DO WORKFLOW: {workflow_json.get('name', 'Sem nome')}")
    print("=" * 80)
    
    for step in sorted(steps, key=lambda x: x['step_number']):
        num = step['step_number']
        nome = step['name']
        step_type = step.get('extra_data', {}).get('step_type', 'unknown')
        role = step.get('required_role', 'N/A')
        
        # Ícone baseado no tipo
        if step_type == 'start':
            icone = "🟢"
        elif step_type == 'end':
            end_type = step.get('extra_data', {}).get('end_type')
            icone = "✅" if end_type == 'success' else "❌"
        elif step_type == 'gateway':
            icone = "🔀"
        elif step_type == 'task':
            icone = "📋"
        else:
            icone = "⚪"
        
        print(f"\n{icone} Step {num}: {nome}")
        print(f"   Tipo: {step_type} | Papel: {role}")
        
        # Mostrar conexões
        if step_type == 'gateway':
            conditions = step.get('extra_data', {}).get('conditions', [])
            if conditions:
                print(f"   Decisões:")
                for cond in conditions:
                    label = cond.get('label', 'N/A')
                    next_step = cond.get('next_step_number', '?')
                    print(f"      → {label}: vai para Step {next_step}")
        
        elif step_type == 'task' or step_type == 'start':
            next_step = step.get('extra_data', {}).get('next_step_number')
            if next_step:
                if next_step < num:
                    print(f"   🔄 LOOP: volta para Step {next_step}")
                else:
                    print(f"   → Próximo: Step {next_step}")
            elif step_type != 'end':
                print(f"   → Próximo: Step {num + 1} (sequencial)")
    
    print("\n" + "=" * 80)


# ===== Função principal para gerar workflow =====
def gerar_workflow(form_id: str) -> dict:
    """
    Gera o workflow JSON completo para um formulário
    
    Args:
        form_id: UUID do formulário no banco de dados
        
    Returns:
        dict: Workflow JSON completo
    """
    try:
        # Criar crew com os agents e tasks
        crew = Crew(
            agents=[analisador_formulario, criador_workflow],
            tasks=[task_analisar_formulario, task_criar_workflow],
            verbose=True
        )
        
        # Executar o crew
        crew_output = crew.kickoff(inputs={"form_id": form_id})
        
        # Extrair o resultado do CrewOutput
        # O resultado final está em crew_output.raw ou crew_output.tasks_output[-1].raw
        if hasattr(crew_output, 'raw'):
            result = crew_output.raw
        elif hasattr(crew_output, 'tasks_output') and crew_output.tasks_output:
            result = crew_output.tasks_output[-1].raw
        else:
            result = str(crew_output)
        
        # Processar o resultado
        if isinstance(result, str):
            # Tentar parsear se vier como string
            try:
                # Remover possíveis markdown code blocks
                result_clean = result.strip()
                if result_clean.startswith("```json"):
                    result_clean = result_clean[7:]  # Remove ```json
                elif result_clean.startswith("```"):
                    result_clean = result_clean[3:]   # Remove ```
                if result_clean.endswith("```"):
                    result_clean = result_clean[:-3]  # Remove ```
                
                result_clean = result_clean.strip()
                workflow_json = json.loads(result_clean)
            except json.JSONDecodeError as e:
                print(f"\n⚠️  Erro ao parsear JSON: {e}")
                print(f"Raw result:\n{result[:500]}...")  # Mostrar primeiros 500 chars
                return {"error": "Resultado não é um JSON válido", "raw_result": result}
        elif isinstance(result, dict):
            workflow_json = result
        else:
            return {"error": f"Tipo de resultado inesperado: {type(result)}", "raw_result": str(result)}
        
        # Aplicar correções automáticas ANTES da validação
        workflow_json = corrigir_workflow_automaticamente(workflow_json)
        
        # Validar o workflow gerado
        is_valid, erros = validar_workflow(workflow_json)
        
        if not is_valid:
            print("\n⚠️  WORKFLOW GERADO COM PROBLEMAS:")
            for erro in erros:
                print(f"   ❌ {erro}")
            print("\n💡 O workflow será retornado mas precisa de correções manuais.")
            workflow_json['_validation_errors'] = erros
        else:
            print("\n✅ Workflow validado com sucesso!")
            
        return workflow_json
        
    except Exception as e:
        import traceback
        return {"error": f"Erro ao gerar workflow: {str(e)}", "traceback": traceback.format_exc()}
