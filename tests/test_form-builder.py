"""
Testes para validar funcionamento dos Agentes de IA
Corrigido para corresponder às implementações reais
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
    "form-builder": "http://localhost:8002"
    # Removi orchestrator e process-designer pois não estão implementados ainda
}

TEST_SCENARIOS = {
    "vacation_request": {
        "description": "Criar um processo simples de aprovação de férias",
        "expected_agents": ["form-builder"],
        "context": {"category": "RH", "department": "TI"}
    },
    "technical_support": {
        "description": "Criar Formulário para abertura de chamado de suporte técnico",
        "expected_agents": ["form-builder"],
        "context": {"category": "Suporte Técnico", "urgency": "medium"}
    },
    "generic_form": {
        "description": "Criar formulário personalizado para coleta de dados",
        "expected_agents": ["form-builder"],
        "context": {"category": "Geral", "fields": ["titulo", "descricao"]}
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
        print("Testando conectividade dos agentes...")
        health_status = {}
        
        async with httpx.AsyncClient(timeout=10) as client:
            for agent_name, endpoint in AGENT_ENDPOINTS.items():
                try:
                    response = await client.get(f"{endpoint}/health")
                    health_status[agent_name] = response.status_code == 200
                    
                    if health_status[agent_name]:
                        print(f"  ✅ {agent_name}: OK")
                        # Mostra dados adicionais de saúde
                        health_data = response.json()
                        print(f"     Status: {health_data.get('status')}")
                        print(f"     Timestamp: {health_data.get('timestamp')}")
                    else:
                        print(f"  ❌ {agent_name}: HTTP {response.status_code}")
                        
                except Exception as e:
                    health_status[agent_name] = False
                    print(f"  ❌ {agent_name}: {str(e)}")
        
        return health_status
    
    async def test_form_builder_capabilities(self) -> Dict:
        """
        Testa o endpoint de capacidades do Form Builder
        """
        print("Testando capacidades do Form Builder...")
        
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(f"{AGENT_ENDPOINTS['form-builder']}/capabilities")
                
                if response.status_code == 200:
                    capabilities = response.json()
                    print(f"  ✅ Capacidades obtidas com sucesso")
                    print(f"  🤖 Agente: {capabilities.get('agent')}")
                    print(f"  🔧 Funcionalidades: {len(capabilities.get('capabilities', []))}")
                    print(f"  📝 Tipos de campo: {len(capabilities.get('supported_field_types', []))}")
                    print(f"  ✔️  Validações: {len(capabilities.get('available_validations', []))}")
                    
                    return {"success": True, "result": capabilities}
                else:
                    print(f"  ❌ HTTP Error: {response.status_code}")
                    return {"success": False, "error": f"HTTP {response.status_code}"}
                    
        except Exception as e:
            print(f"  ❌ Erro: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def test_form_builder_templates(self) -> Dict:
        """
        Testa o endpoint de templates do Form Builder
        """
        print("Testando templates do Form Builder...")
        
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(f"{AGENT_ENDPOINTS['form-builder']}/templates")
                
                if response.status_code == 200:
                    templates = response.json()
                    print(f"  ✅ Templates obtidos com sucesso")
                    for template_name, fields in templates.items():
                        print(f"  📋 {template_name}: {len(fields)} campos")
                    
                    return {"success": True, "result": templates}
                else:
                    print(f"  ❌ HTTP Error: {response.status_code}")
                    return {"success": False, "error": f"HTTP {response.status_code}"}
                    
        except Exception as e:
            print(f"  ❌ Erro: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def test_form_creation(self, scenario_name: str) -> Dict:
        """
        Testa criação de formulário baseado em cenário
        """
        scenario = TEST_SCENARIOS[scenario_name]
        print(f"Testando criação de formulário: {scenario_name}")
        print(f"   Descrição: {scenario['description']}")
        
        test_request = {
            "task": scenario["description"],
            "parameters": scenario.get("context", {}),
            "metadata": {"test_scenario": scenario_name}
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
                        print(f"  📋 ID: {form_schema.get('id')}")
                        print(f"  📝 Nome: {form_schema.get('name')}")
                        print(f"  🔧 Campos: {len(form_schema.get('fields', []))}")
                        print(f"  ⏱️  Tempo estimado: {form_data.get('estimated_completion_time')} min")
                        print(f"  🎨 Tema: {form_schema.get('theme')}")
                        
                        # Validações adicionais
                        fields = form_schema.get('fields', [])
                        required_fields = [
                            f for f in fields 
                            if any(v.get('type') == 'required' for v in f.get('validations', []))
                        ]
                        print(f"  ✔️  Campos obrigatórios: {len(required_fields)}")
                        
                        # Verifica seções do layout
                        sections = form_schema.get('layout', {}).get('sections', [])
                        if sections:
                            print(f"  📑 Seções: {len(sections)}")
                            for section in sections:
                                print(f"     - {section.get('title')}: {len(section.get('fields', []))} campos")
                        
                        return {"success": True, "result": result, "form_schema": form_schema}
                    else:
                        print(f"  ❌ Falha na criação: {result.get('error')}")
                        return {"success": False, "error": result.get('error')}
                else:
                    print(f"  ❌ HTTP Error: {response.status_code}")
                    return {"success": False, "error": response.text}
                    
        except Exception as e:
            print(f"  ❌ Erro: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def test_form_validation(self, form_schema: Dict) -> Dict:
        """
        Testa validação de schema de formulário
        """
        print("Testando validação de formulário...")
        
        test_request = {
            "task": "validar formulário",
            "parameters": {
                "form_schema": form_schema
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.post(
                    f"{AGENT_ENDPOINTS['form-builder']}/execute",
                    json=test_request
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("success"):
                        validation_data = result.get("result", {})
                        
                        print(f"  ✅ Validação executada")
                        print(f"  ✔️  Válido: {'Sim' if validation_data.get('is_valid') else 'Não'}")
                        print(f"  ❌ Erros: {len(validation_data.get('errors', []))}")
                        print(f"  ⚠️  Avisos: {len(validation_data.get('warnings', []))}")
                        print(f"  💡 Sugestões: {len(validation_data.get('suggestions', []))}")
                        
                        # Mostra detalhes se houver problemas
                        if validation_data.get('errors'):
                            for error in validation_data['errors']:
                                print(f"     ❌ {error}")
                        
                        if validation_data.get('warnings'):
                            for warning in validation_data['warnings']:
                                print(f"     ⚠️  {warning}")
                        
                        return {"success": True, "result": result}
                    else:
                        print(f"  ❌ Falha na validação: {result.get('error')}")
                        return {"success": False, "error": result.get('error')}
                else:
                    print(f"  ❌ HTTP Error: {response.status_code}")
                    return {"success": False, "error": response.text}
                    
        except Exception as e:
            print(f"  ❌ Erro: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def test_form_optimization(self, form_schema: Dict) -> Dict:
        """
        Testa otimização de UX do formulário
        """
        print("Testando otimização de UX...")
        
        test_request = {
            "task": "otimizar formulário",
            "parameters": {
                "form_schema": form_schema
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.post(
                    f"{AGENT_ENDPOINTS['form-builder']}/execute",
                    json=test_request
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("success"):
                        optimization_data = result.get("result", {})
                        
                        print(f"  ✅ Otimização executada")
                        print(f"  📊 Score UX: {optimization_data.get('ux_score', 'N/A')}")
                        print(f"  📉 Taxa de abandono estimada: {optimization_data.get('estimated_abandonment_rate', 'N/A')}%")
                        print(f"  💡 Sugestões: {len(optimization_data.get('suggestions', []))}")
                        
                        # Mostra sugestões
                        for suggestion in optimization_data.get('suggestions', []):
                            impact = suggestion.get('impact', 'unknown')
                            print(f"     💡 [{impact.upper()}] {suggestion.get('suggestion')}")
                        
                        return {"success": True, "result": result}
                    else:
                        print(f"  ❌ Falha na otimização: {result.get('error')}")
                        return {"success": False, "error": result.get('error')}
                else:
                    print(f"  ❌ HTTP Error: {response.status_code}")
                    return {"success": False, "error": response.text}
                    
        except Exception as e:
            print(f"  ❌ Erro: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def test_form_preview(self, form_schema: Dict) -> Dict:
        """
        Testa geração de preview HTML
        """
        print("Testando geração de preview...")
        
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.post(
                    f"{AGENT_ENDPOINTS['form-builder']}/preview",
                    json=form_schema
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("success"):
                        html = result.get("html", "")
                        
                        print(f"  ✅ Preview HTML gerado")
                        print(f"  📄 Tamanho: {len(html)} caracteres")
                        print(f"  🔧 Contém <form>: {'Sim' if '<form>' in html else 'Não'}")
                        print(f"  📝 Contém inputs: {'Sim' if '<input' in html else 'Não'}")
                        
                        return {"success": True, "result": result, "html_size": len(html)}
                    else:
                        print(f"  ❌ Falha na geração: {result.get('error')}")
                        return {"success": False, "error": result.get('error')}
                else:
                    print(f"  ❌ HTTP Error: {response.status_code}")
                    return {"success": False, "error": response.text}
                    
        except Exception as e:
            print(f"  ❌ Erro: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def run_comprehensive_test(self) -> Dict:
        """
        Executa teste completo do Form Builder
        """
        self.start_time = datetime.now()
        self.results = []
        
        print("Iniciando teste completo do Form Builder...")
        print("=" * 60)
        
        # 1. Teste de conectividade
        health_result = await self.test_agent_health()
        self.results.append({
            "test": "health_check",
            "success": all(health_result.values()),
            "details": health_result
        })
        
        if not all(health_result.values()):
            print("\n❌ Form Builder não está respondendo. Verifique se está rodando na porta 8002.")
            return self.generate_report()
        
        print()
        
        # 2. Teste de capacidades
        capabilities_result = await self.test_form_builder_capabilities()
        self.results.append({
            "test": "capabilities",
            "success": capabilities_result.get("success", False),
            "details": capabilities_result
        })
        
        print()
        
        # 3. Teste de templates
        templates_result = await self.test_form_builder_templates()
        self.results.append({
            "test": "templates",
            "success": templates_result.get("success", False),
            "details": templates_result
        })
        
        print()
        
        # 4. Testes de criação para cada cenário
        created_forms = {}
        for scenario_name in TEST_SCENARIOS.keys():
            creation_result = await self.test_form_creation(scenario_name)
            self.results.append({
                "test": f"form_creation_{scenario_name}",
                "success": creation_result.get("success", False),
                "details": creation_result
            })
            
            # Guarda o schema para testes subsequentes
            if creation_result.get("success"):
                created_forms[scenario_name] = creation_result.get("form_schema")
            
            print()
        
        # 5. Testes de validação e otimização usando formulários criados
        if created_forms:
            # Pega o primeiro formulário criado para testes adicionais
            test_form = list(created_forms.values())[0]
            
            # Teste de validação
            validation_result = await self.test_form_validation(test_form)
            self.results.append({
                "test": "form_validation",
                "success": validation_result.get("success", False),
                "details": validation_result
            })
            
            print()
            
            # Teste de otimização
            optimization_result = await self.test_form_optimization(test_form)
            self.results.append({
                "test": "form_optimization",
                "success": optimization_result.get("success", False),
                "details": optimization_result
            })
            
            print()
            
            # Teste de preview
            preview_result = await self.test_form_preview(test_form)
            self.results.append({
                "test": "form_preview",
                "success": preview_result.get("success", False),
                "details": preview_result
            })
        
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
        
        print("=" * 60)
        print("📊 RELATÓRIO FINAL DOS TESTES - FORM BUILDER AGENT")
        print("=" * 60)
        print(f"⏱️  Duração total: {duration:.2f} segundos")
        print(f"📈 Testes executados: {total_tests}")
        print(f"✅ Testes aprovados: {passed_tests}")
        print(f"❌ Testes falharam: {failed_tests}")
        print(f"📊 Taxa de sucesso: {success_rate:.1f}%")
        print()
        
        # Detalhes por categoria de teste
        test_categories = {}
        for result in self.results:
            category = result["test"].split("_")[0]
            if category not in test_categories:
                test_categories[category] = {"passed": 0, "failed": 0}
            
            if result["success"]:
                test_categories[category]["passed"] += 1
            else:
                test_categories[category]["failed"] += 1
        
        print("📋 RESUMO POR CATEGORIA:")
        for category, stats in test_categories.items():
            total_cat = stats["passed"] + stats["failed"]
            rate_cat = (stats["passed"] / total_cat * 100) if total_cat > 0 else 0
            print(f"  {category.upper()}: {stats['passed']}/{total_cat} ({rate_cat:.1f}%)")
        print()
        
        if failed_tests > 0:
            print("❌ TESTES QUE FALHARAM:")
            for result in self.results:
                if not result["success"]:
                    error_msg = result["details"].get("error", "Erro desconhecido")
                    print(f"  - {result['test']}: {error_msg}")
            print()
        
        print("✅ STATUS GERAL:")
        if success_rate >= 90:
            print("  🎉 Form Builder Agent está funcionando perfeitamente!")
            print("  ✔️  Todas as funcionalidades principais estão operacionais")
            print("  🚀 Pronto para uso em produção")
        elif success_rate >= 70:
            print("  ✅ Form Builder Agent está funcionando bem")
            print("  ⚠️  Algumas funcionalidades precisam de ajustes")
            print("  🔧 Revise os testes que falharam")
        else:
            print("  ❌ Form Builder Agent precisa de correções")
            print("  🔧 Verifique os logs: docker-compose logs form-builder")
            print("  🔄 Reinicie o serviço: docker-compose restart form-builder")
        
        return {
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": duration,
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "success_rate": success_rate,
            "test_categories": test_categories,
            "results": self.results
        }

# =============================================
# TESTES ESPECÍFICOS PARA DIFERENTES TIPOS DE CAMPO
# =============================================

class FieldTypeTests:
    """
    Testes específicos para validar diferentes tipos de campos
    """
    
    @staticmethod
    async def test_all_field_types():
        """
        Testa a criação de formulários com todos os tipos de campo suportados
        """
        print("🔧 Testando todos os tipos de campo...")
        
        field_type_scenarios = {
            "basic_fields": "Criar formulário com campos de texto, email, número e data",
            "selection_fields": "Criar formulário com campos select, radio e checkbox",
            "advanced_fields": "Criar formulário com upload de arquivo, telefone e URL",
            "complex_form": "Criar formulário completo com todos os tipos de campo e validações"
        }
        
        async with httpx.AsyncClient(timeout=30) as client:
            for scenario_name, description in field_type_scenarios.items():
                print(f"  Testando: {scenario_name}")
                
                try:
                    response = await client.post(
                        f"{AGENT_ENDPOINTS['form-builder']}/execute",
                        json={
                            "task": description,
                            "parameters": {"test_mode": True, "scenario": scenario_name}
                        }
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        if result.get("success"):
                            form_data = result.get("result", {})
                            field_count = len(form_data.get("form_schema", {}).get("fields", []))
                            completion_time = form_data.get("estimated_completion_time", 0)
                            
                            print(f"    ✅ Formulário criado: {field_count} campos, {completion_time}min")
                        else:
                            print(f"    ❌ Falha: {result.get('error')}")
                    else:
                        print(f"    ❌ HTTP {response.status_code}")
                        
                except Exception as e:
                    print(f"    ❌ Erro: {str(e)}")
                    
                print()

# =============================================
# SCRIPT PRINCIPAL
# =============================================

async def main():
    """
    Executa todos os testes do Form Builder Agent
    """
    print("🚀 SISTEMA DE TESTES - FORM BUILDER AGENT")
    print("=" * 60)
    print(f"Data/Hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Endpoint: {AGENT_ENDPOINTS['form-builder']}")
    print()
    
    tester = AgentTester()
    
    # Executa testes principais
    report = await tester.run_comprehensive_test()
    
    # Testes específicos de tipos de campo
    print("\n🔬 TESTES ESPECÍFICOS - TIPOS DE CAMPO")
    print("=" * 60)
    
    field_tests = FieldTypeTests()
    await field_tests.test_all_field_types()
    
    # Salva relatório
    report_file = f"form_builder_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\n📄 Relatório salvo em: {report_file}")
    
    return report

if __name__ == "__main__":
    print("Iniciando testes do Form Builder Agent...")
    print("Certifique-se de que o serviço está rodando: docker-compose up -d form-builder")
    print("Ou execute diretamente: uvicorn main:app --host 0.0.0.0 --port 8002")
    print()
    
    # Executa os testes
    report = asyncio.run(main())
    
    # Exit code baseado no resultado
    exit_code = 0 if report["success_rate"] >= 80 else 1
    exit(exit_code)