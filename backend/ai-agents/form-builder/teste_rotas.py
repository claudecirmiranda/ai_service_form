"""
Script para testar todas as rotas da API Form Builder - Versão Atualizada
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8002"

def print_separator(title=""):
    """Imprime um separador visual"""
    if title:
        print(f"\n{'='*20} {title} {'='*20}")
    else:
        print("="*60)

def test_health():
    """Testa a rota de health check"""
    print("🏥 Testando /health...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Status: {data.get('status')}")
        print(f"Agent: {data.get('agent')}")
        print(f"API Key: {'✅ Configurada' if data.get('api_key_configured') else '❌ Não configurada'}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def test_capabilities():
    """Testa a rota de capacidades"""
    print("\n🧠 Testando /capabilities...")
    try:
        response = requests.get(f"{BASE_URL}/capabilities")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Agent: {data.get('agent')}")
        print(f"Version: {data.get('version')}")
        print(f"Capacidades: {len(data.get('capabilities', []))}")
        print(f"Tipos de campo: {len(data.get('supported_field_types', []))}")
        print(f"Templates: {data.get('templates')}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def test_templates():
    """Testa a rota de templates"""
    print("\n📋 Testando /templates...")
    try:
        response = requests.get(f"{BASE_URL}/templates")
        print(f"Status: {response.status_code}")
        data = response.json()
        templates = list(data.keys())
        print(f"Templates disponíveis: {templates}")
        
        for template_name in templates[:2]:  # Testar os primeiros 2 templates
            print(f"  - {template_name}: {data[template_name]['name']}")
            
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def test_execute():
    """Testa a rota /execute"""
    print("\n⚡ Testando /execute...")
    try:
        payload = {
            "task": "Criar um formulário de solicitação de férias para funcionários",
            "parameters": {
                "category": "RH",
                "department": "Recursos Humanos",
                "type": "vacation_request"
            },
            "metadata": {
                "expected_agents": ["form-builder"],
                "priority": "high"
            }
        }
        
        print("📤 Enviando requisição...")
        response = requests.post(
            f"{BASE_URL}/execute",
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=30
        )
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            if data.get('success'):
                result = data.get('result', {})
                form_schema = result.get('form_schema', {})
                print(f"Form Name: {form_schema.get('name')}")
                print(f"Form Description: {form_schema.get('description')}")
                print(f"Fields: {len(form_schema.get('fields', []))}")
                print(f"Estimated Time: {result.get('estimated_completion_time')} min")
            else:
                print(f"Error: {data.get('error')}")
        else:
            print(f"Response: {response.text}")
            
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def test_preview():
    """Testa a rota /preview"""
    print("\n👁️ Testando /preview...")
    try:
        payload = {
            "name": "Formulário de Teste",
            "description": "Formulário para teste de preview",
            "fields": [
                {
                    "id": "nome_completo",
                    "name": "nome_completo",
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
                    "id": "categoria",
                    "name": "categoria",
                    "label": "Categoria",
                    "type": "select",
                    "options": [
                        {"value": "vendas", "label": "Vendas"},
                        {"value": "suporte", "label": "Suporte"},
                        {"value": "financeiro", "label": "Financeiro"}
                    ],
                    "validations": [{"type": "required", "message": "Categoria é obrigatória"}],
                    "order": 3
                },
                {
                    "id": "mensagem",
                    "name": "mensagem",
                    "label": "Mensagem",
                    "type": "textarea",
                    "placeholder": "Digite sua mensagem...",
                    "properties": {"rows": 4},
                    "order": 4
                }
            ]
        }
        
        response = requests.post(
            f"{BASE_URL}/preview",
            headers={"Content-Type": "application/json"},
            json=payload
        )
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            if data.get('success'):
                html = data.get('html', '')
                print(f"HTML gerado: {len(html)} caracteres")
                
                # Salvar HTML para visualização
                filename = f'preview_test_{int(time.time())}.html'
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(html)
                print(f"💾 HTML salvo em {filename}")
            else:
                print(f"Error: {data.get('error')}")
        else:
            print(f"Response: {response.text}")
            
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def test_generate_form_llm():
    """Testa a rota /generate-form-llm"""
    print("\n🤖 Testando /generate-form-llm...")
    try:
        payload = {
            "prompt": "Criar um formulário completo de avaliação de evento com campos para dados pessoais, avaliação do evento, palestrantes e sugestões",
            "context": {
                "category": "Eventos",
                "department": "Marketing",
                "event_type": "workshop"
            }
        }
        
        print("🤖 Gerando formulário com IA...")
        response = requests.post(
            f"{BASE_URL}/generate-form-llm",
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=45
        )
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            if data.get('success'):
                result = data.get('result', {})
                form_schema = result.get('form_schema', {})
                print(f"Form Name: {form_schema.get('name')}")
                print(f"Form Description: {form_schema.get('description')}")
                print(f"Fields: {len(form_schema.get('fields', []))}")
                print(f"Estimated Time: {result.get('estimated_completion_time')} min")
                
                # Mostrar alguns campos como exemplo
                fields = form_schema.get('fields', [])
                if fields:
                    print("📝 Primeiros campos gerados:")
                    for field in fields[:3]:
                        print(f"  - {field.get('label')} ({field.get('type')})")
                        
            else:
                print(f"Error: {data.get('error')}")
        else:
            print(f"Response: {response.text}")
            
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def test_validate():
    """Testa a rota /validate"""
    print("\n✅ Testando /validate...")
    try:
        payload = {
            "name": "Formulário de Teste",
            "fields": [
                {
                    "id": "nome",
                    "name": "nome",
                    "label": "Nome",
                    "type": "text",
                    "validations": [{"type": "required", "message": "Nome é obrigatório"}]
                },
                {
                    "id": "email",
                    "name": "email",
                    "label": "E-mail",
                    "type": "email",
                    "validations": [{"type": "required", "message": "E-mail é obrigatório"}]
                }
            ]
        }
        
        response = requests.post(
            f"{BASE_URL}/validate",
            headers={"Content-Type": "application/json"},
            json=payload
        )
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            if data.get('success'):
                validation = data.get('validation', {})
                print(f"Is Valid: {validation.get('is_valid')}")
                print(f"Errors: {len(validation.get('errors', []))}")
                print(f"Warnings: {len(validation.get('warnings', []))}")
                
                if validation.get('errors'):
                    print("🔴 Erros encontrados:")
                    for error in validation.get('errors'):
                        print(f"  - {error}")
                        
                if validation.get('warnings'):
                    print("🟡 Avisos:")
                    for warning in validation.get('warnings'):
                        print(f"  - {warning}")
            else:
                print(f"Error: {data.get('error')}")
        else:
            print(f"Response: {response.text}")
            
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def test_specific_template():
    """Testa a rota /template/{template_name}"""
    print("\n📄 Testando /template/contact_form...")
    try:
        response = requests.get(f"{BASE_URL}/template/contact_form")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            if data.get('success'):
                template = data.get('template', {})
                print(f"Template Name: {template.get('name')}")
                print(f"Fields: {len(template.get('fields', []))}")
            else:
                print(f"Error: {data.get('error')}")
        else:
            print(f"Response: {response.text}")
            
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def test_full_workflow():
    """Testa um workflow completo: gerar → validar → preview"""
    print("\n🔄 Testando workflow completo...")
    try:
        # 1. Gerar formulário
        print("1️⃣ Gerando formulário...")
        generate_payload = {
            "prompt": "Formulário de inscrição em curso online com nome, email, telefone, curso desejado e motivação",
            "context": {"category": "Educação"}
        }
        
        response1 = requests.post(
            f"{BASE_URL}/generate-form-llm",
            headers={"Content-Type": "application/json"},
            json=generate_payload,
            timeout=30
        )
        
        if response1.status_code != 200:
            print("❌ Falha na geração")
            return False
            
        form_data = response1.json()
        if not form_data.get('success'):
            print("❌ Falha na geração")
            return False
            
        form_schema = form_data['result']['form_schema']
        print(f"✅ Formulário gerado: {form_schema['name']}")
        
        # 2. Validar formulário
        print("2️⃣ Validando formulário...")
        response2 = requests.post(
            f"{BASE_URL}/validate",
            headers={"Content-Type": "application/json"},
            json=form_schema
        )
        
        if response2.status_code == 200:
            validation_data = response2.json()
            if validation_data.get('success'):
                is_valid = validation_data['validation']['is_valid']
                print(f"✅ Validação: {'Válido' if is_valid else 'Inválido'}")
            else:
                print("❌ Falha na validação")
        
        # 3. Gerar preview
        print("3️⃣ Gerando preview...")
        response3 = requests.post(
            f"{BASE_URL}/preview",
            headers={"Content-Type": "application/json"},
            json=form_schema
        )
        
        if response3.status_code == 200:
            preview_data = response3.json()
            if preview_data.get('success'):
                html = preview_data.get('html', '')
                filename = f'workflow_test_{int(time.time())}.html'
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(html)
                print(f"✅ Preview salvo em {filename}")
            else:
                print("❌ Falha no preview")
        
        print("🎉 Workflow completo executado com sucesso!")
        return True
        
    except Exception as e:
        print(f"❌ Erro no workflow: {e}")
        return False

def main():
    """Executa todos os testes"""
    print_separator("TESTE COMPLETO - FORM BUILDER API")
    print(f"🕐 Iniciado em: {datetime.now().strftime('%H:%M:%S')}")
    print(f"🌐 Base URL: {BASE_URL}")
    
    tests = [
        ("Health Check", test_health),
        ("Capabilities", test_capabilities),
        ("Templates", test_templates),
        ("Template Específico", test_specific_template),
        ("Execute", test_execute),
        ("Generate Form LLM", test_generate_form_llm),
        ("Validate", test_validate),
        ("Preview", test_preview),
        ("Workflow Completo", test_full_workflow)
    ]
    
    results = []
    start_time = time.time()
    
    for name, test_func in tests:
        print_separator(name)
        success = test_func()
        results.append((name, success))
        
        if success:
            print(f"✅ {name}: PASSOU")
        else:
            print(f"❌ {name}: FALHOU")
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    print_separator("RESUMO DOS TESTES")
    print(f"⏱️  Tempo de execução: {execution_time:.2f}s")
    print(f"🕐 Finalizado em: {datetime.now().strftime('%H:%M:%S')}")
    print()
    
    passed = 0
    for name, success in results:
        status = "✅ PASSOU" if success else "❌ FALHOU"
        print(f"  {name:.<30} {status}")
        if success:
            passed += 1
    
    print(f"\n🎯 Resultados finais: {passed}/{len(results)} testes passaram")
    
    if passed == len(results):
        print("🎉 Todos os testes passaram! API funcionando perfeitamente.")
    elif passed >= len(results) * 0.8:
        print("✅ Maioria dos testes passou. API funcionando bem.")
    else:
        print("⚠️  Vários testes falharam. Verificar configuração da API.")

if __name__ == "__main__":
    main()