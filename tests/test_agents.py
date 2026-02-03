"""
Testes para validar funcionamento dos Agentes de IA
Pode ser executado para verificar se o setup está correto
"""

import asyncio
import httpx
import json
from datetime import datetime
from typing import Dict, List

# =============================================
# CONFIGURAÇÕES DE TESTE
# =============================================

AGENT_ENDPOINTS = {
    "orchestrator": "http://localhost:8000",
    "process-designer": "http://localhost:8001", 
    "form-builder": "http://localhost:8002"
}

TEST_SCENARIOS = {
    "simple_approval": {
        "description": "Criar um processo simples de aprovação de férias",
        "expected_agents": ["process-designer", "form-builder"],
        "context": {"category": "RH", "department": "TI"}
    },
    "technical_support": {
        "description": "Formulário para abertura de chamado de suporte técnico",
        "expected_agents": ["form-builder"],
        "context": {"category": "Suporte Técnico", "urgency": "medium"}
    },
    "purchase_request": {
        "description": "Processo de solicitação de compra com múltiplas aprovações",
        "expected_agents": ["process-designer", "form-builder"],
        "context": {"category": "Compras", "value_limit": 5000}
    }
}

# =============================================
# CLASSE DE TESTES
# =============================================

class AgentTester:
    def __init__(self):
        self.results = []
        self.start_time = None
    
    async def test_agent_health(self) -> Dict[str, bool]:
        """
        Testa se todos os agentes estão respondendo
        """
        print("🔍 Testando conectividade dos agentes...")
        health_status = {}
        
        async with httpx.AsyncClient(timeout=10) as client:
            for agent_name, endpoint in AGENT_ENDPOINTS.items():
                try:
                    response = await client.get(f"{endpoint}/health")
                    health_status[agent_name] = response.status_code == 200
                    
                    if health_status[agent_name]:
                        print(f"  ✅ {agent_name}: OK")
                    else:
                        print(f"  ❌ {agent_name}: HTTP {response.status_code}")
                        
                except Exception as e:
                    health_status[agent_name] = False
                    print(f"  ❌ {agent_name}: {str(e)}")
        
        return health_status
    
    async def test_orchestrator_analysis(self, scenario: Dict) -> Dict:
        """
        Testa capacidade de análise do orchestrator
        """
        print(f"🧠 Testando análise: {scenario['description']}")
        
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    f"{AGENT_ENDPOINTS['orchestrator']}/orchestrate",
                    json={
                        "task_type": "ANALYZE_REQUEST",
                        "user_input": scenario["description"],
                        "context": scenario.get("context", {}),
                        "metadata": {"test_mode": True}
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"  ✅ Análise bem-sucedida")
                    print(f"  📊 Agentes identificados: {result.get('result', {}).get('agents_executed', [])}")
                    return {"success": True, "result": result}
                else:
                    print(f"  ❌ Falha na análise: HTTP {response.status_code}")
                    return {"success": False, "error": response.text}
                    
        except Exception as e:
            print(f"  ❌ Erro na análise: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def test_process_designer(self) -> Dict:
        """
        Testa criação de processo BPMN
        """
        print("⚙️ Testando Process Designer...")
        
        test_request = {
            "task": "Criar processo de solicitação de férias com aprovação do supervisor",
            "parameters": {
                "category": "RH",
                "approval_levels": 1,
                "sla_hours": 48
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    f"{AGENT_ENDPOINTS['process-designer']}/execute",
                    json=test_request
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("success"):
                        process_data = result.get("result", {})
                        bpmn_xml = process_data.get("bpmn_xml", "")
                        
                        print(f"  ✅ Processo criado com sucesso")
                        print(f"  📋 Nome: {process_data.get('process', {}).get('name', 'N/A')}")
                        print(f"  🔧 Elementos BPMN: {len(process_data.get('process', {}).get('elements', []))}")
                        print(f"  📄 XML gerado: {'Sim' if bpmn_xml else 'Não'}")
                        
                        return {"success": True, "result": result}
                    else:
                        print(f"  ❌ Falha na criação: {result.get('error')}")
                        return {"success": False, "error": result.get('error')}
                else:
                    print(f"  ❌ HTTP Error: {response.status_code}")
                    return {"success": False, "error": response.text}
                    
        except Exception as e:
            print(f"  ❌ Erro: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def test_form_builder(self) -> Dict:
        """
        Testa criação de formulário
        """
        print("📝 Testando Form Builder...")
        
        test_request = {
            "task": "Criar formulário para solicitação de suporte técnico",
            "parameters": {
                "category": "Suporte Técnico",
                "fields_required": ["problema", "urgencia", "screenshot"],
                "max_completion_time": 5
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    f"{AGENT_ENDPOINTS['form-builder']}/execute",
                    json=test_request
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("success"):
                        form_data = result.get("result", {})
                        form_schema = form_data.get("form_schema", {})
                        
                        print(f"  ✅ Formulário criado com sucesso")
                        print(f"  📋 Nome: {form_schema.get('name', 'N/A')}")
                        print(f"  🔧 Campos: {len(form_schema.get('fields', []))}")
                        print(f"  ⏱️  Tempo estimado: {form_data.get('estimated_completion_time', 'N/A')} min")
                        
                        return {"success": True, "result": result}
                    else:
                        print(f"  ❌ Falha na criação: {result.get('error')}")
                        return {"success": False, "error": result.get('error')}
                else:
                    print(f"  ❌ HTTP Error: {response.status_code}")
                    return {"success": False, "error": response.text}
                    
        except Exception as e:
            print(f"  ❌ Erro: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def test_end_to_end_scenario(self, scenario_name: str) -> Dict:
        """
        Testa um cenário completo end-to-end
        """
        scenario = TEST_SCENARIOS[scenario_name]
        print(f"🎯 Testando cenário completo: {scenario_name}")
        print(f"   Descrição: {scenario['description']}")
        
        try:
            # Teste via orchestrator
            async with httpx.AsyncClient(timeout=60) as client:
                response = await client.post(
                    f"{AGENT_ENDPOINTS['orchestrator']}/orchestrate",
                    json={
                        "task_type": "CREATE_PROCESS",
                        "user_input": scenario["description"],
                        "context": scenario.get("context", {}),
                        "metadata": {"test_scenario": scenario_name}
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("success"):
                        execution_result = result.get("result", {})
                        agents_used = execution_result.get("agents_executed", [])
                        
                        print(f"  ✅ Cenário executado com sucesso")
                        print(f"  🤖 Agentes utilizados: {', '.join(agents_used)}")
                        print(f"  ⏱️  Tempo de execução: {result.get('execution_time', 'N/A')}s")
                        print(f"  📊 Sucessos: {execution_result.get('success_count', 0)}")
                        print(f"  ❗ Erros: {execution_result.get('error_count', 0)}")
                        
                        return {"success": True, "result": result}
                    else:
                        print(f"  ❌ Falha no cenário: {result.get('error')}")
                        return {"success": False, "error": result.get('error')}
                else:
                    print(f"  ❌ HTTP Error: {response.status_code}")
                    return {"success": False, "error": response.text}
                    
        except Exception as e:
            print(f"  ❌ Erro no cenário: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def run_all_tests(self) -> Dict:
        """
        Executa todos os testes e gera relatório
        """
        self.start_time = datetime.now()
        self.results = []
        
        print("🧪 Iniciando bateria completa de testes...")
        print("=" * 50)
        
        # 1. Teste de conectividade
        health_result = await self.test_agent_health()
        self.results.append({
            "test": "health_check",
            "success": all(health_result.values()),
            "details": health_result
        })
        
        # Se algum agente não estiver funcionando, para os testes
        if not all(health_result.values()):
            print("\n❌ Alguns agentes não estão respondendo. Verifique a configuração.")
            return self.generate_report()
        
        print()
        
        # 2. Testes individuais dos agentes
        process_result = await self.test_process_designer()
        self.results.append({
            "test": "process_designer",
            "success": process_result.get("success", False),
            "details": process_result
        })
        
        print()
        
        form_result = await self.test_form_builder()
        self.results.append({
            "test": "form_builder", 
            "success": form_result.get("success", False),
            "details": form_result
        })
        
        print()
        
        # 3. Testes de cenários end-to-end
        for scenario_name in TEST_SCENARIOS.keys():
            scenario_result = await self.test_end_to_end_scenario(scenario_name)
            self.results.append({
                "test": f"scenario_{scenario_name}",
                "success": scenario_result.get("success", False),
                "details": scenario_result
            })
            print()
        
        return self.generate_report()
    
    def generate_report(self) -> Dict:
        """
        Gera relatório final dos testes
        """
        end_time = datetime.now()
        duration = (end_time - self.start_time).total_seconds() if self.start_time else 0
        
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r["success"])
        failed_tests = total_tests - passed_tests
        
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        print("=" * 50)
        print("📊 RELATÓRIO FINAL DOS TESTES")
        print("=" * 50)
        print(f"⏱️  Duração total: {duration:.2f} segundos")
        print(f"📈 Testes executados: {total_tests}")
        print(f"✅ Testes aprovados: {passed_tests}")
        print(f"❌ Testes falharam: {failed_tests}")
        print(f"📊 Taxa de sucesso: {success_rate:.1f}%")
        print()
        
        if failed_tests > 0:
            print("❌ TESTES QUE FALHARAM:")
            for result in self.results:
                if not result["success"]:
                    print(f"  - {result['test']}: {result['details'].get('error', 'Erro desconhecido')}")
            print()
        
        print("✅ PRÓXIMOS PASSOS:")
        if success_rate >= 80:
            print("  🎉 Setup básico está funcionando!")
            print("  📝 Você pode começar a desenvolver as funcionalidades específicas")
            print("  🔧 Configure as API keys se ainda não fez")
        else:
            print("  🔧 Verifique os logs dos serviços que falharam")
            print("  📋 Execute: docker-compose logs [service_name]")
            print("  🔄 Reinicie os serviços: docker-compose restart")
        
        return {
            "duration_seconds": duration,
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "success_rate": success_rate,
            "results": self.results
        }

# =============================================
# TESTES ESPECÍFICOS PARA DESENVOLVIMENTO
# =============================================

class DevelopmentTests:
    """
    Testes específicos para validar funcionalidades durante desenvolvimento
    """
    
    @staticmethod
    async def test_bpmn_generation():
        """
        Testa geração específica de BPMN
        """
        print("🔧 Teste específico: Geração BPMN")
        
        test_cases = [
            "Processo simples: solicitar → aprovar → notificar",
            "Processo com gateway: solicitar → validar → (aprovado/rejeitado) → notificar",
            "Processo paralelo: solicitar → (aprovação supervisor + aprovação financeiro) → consolidar → finalizar"
        ]
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"  Teste {i}: {test_case}")
            
            try:
                async with httpx.AsyncClient(timeout=30) as client:
                    response = await client.post(
                        f"{AGENT_ENDPOINTS['process-designer']}/execute",
                        json={
                            "task": f"Criar processo BPMN: {test_case}",
                            "parameters": {"test_mode": True}
                        }
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        if result.get("success"):
                            print(f"    ✅ BPMN gerado com sucesso")
                        else:
                            print(f"    ❌ Falha: {result.get('error')}")
                    else:
                        print(f"    ❌ HTTP {response.status_code}")
                        
            except Exception as e:
                print(f"    ❌ Erro: {str(e)}")
    
    @staticmethod
    async def test_form_field_types():
        """
        Testa geração de diferentes tipos de campos
        """
        print("📝 Teste específico: Tipos de Campo")
        
        field_requirements = [
            "Formulário com campo de texto, e-mail e data",
            "Formulário com upload de arquivo e seleção múltipla", 
            "Formulário com campos condicionais baseados em seleção"
        ]
        
        for i, requirement in enumerate(field_requirements, 1):
            print(f"  Teste {i}: {requirement}")
            
            try:
                async with httpx.AsyncClient(timeout=30) as client:
                    response = await client.post(
                        f"{AGENT_ENDPOINTS['form-builder']}/execute",
                        json={
                            "task": f"Criar formulário: {requirement}",
                            "parameters": {"test_mode": True}
                        }
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        if result.get("success"):
                            form_data = result.get("result", {})
                            field_count = len(form_data.get("form_schema", {}).get("fields", []))
                            print(f"    ✅ Formulário criado com {field_count} campos")
                        else:
                            print(f"    ❌ Falha: {result.get('error')}")
                    else:
                        print(f"    ❌ HTTP {response.status_code}")
                        
            except Exception as e:
                print(f"    ❌ Erro: {str(e)}")

# =============================================
# SCRIPT PRINCIPAL
# =============================================

async def main():
    """
    Executa todos os testes
    """
    print("🚀 SISTEMA DE TESTES - AGENTES DE IA")
    print("=" * 50)
    print(f"Data/Hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    tester = AgentTester()
    
    # Executa testes principais
    report = await tester.run_all_tests()
    
    # Testes específicos de desenvolvimento (opcional)
    print("\n🔬 TESTES ESPECÍFICOS DE DESENVOLVIMENTO")
    print("=" * 50)
    
    dev_tests = DevelopmentTests()
    await dev_tests.test_bpmn_generation()
    print()
    await dev_tests.test_form_field_types()
    
    # Salva relatório
    report_file = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2, default=str)
    
    print(f"\n📄 Relatório salvo em: {report_file}")
    
    return report

if __name__ == "__main__":
    print("Iniciando testes dos agentes...")
    print("Certifique-se de que os serviços estão rodando: docker-compose up -d")
    print()
    
    # Executa os testes
    report = asyncio.run(main())
    
    # Exit code baseado no resultado
    exit_code = 0 if report["success_rate"] >= 80 else 1
    exit(exit_code)