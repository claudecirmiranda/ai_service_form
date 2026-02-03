"""
Script de teste para o Form Builder Agent
Testa diferentes cenários e verifica a instalação
"""

import os
import asyncio
import json
import sys
from dotenv import load_dotenv

# Verificar dependências
def check_dependencies():
    """Verifica se todas as dependências estão instaladas"""
    missing = []
    
    try:
        import anthropic
        print("✅ anthropic instalado")
        print(f"   Versão: {anthropic.__version__}")
    except ImportError:
        missing.append("anthropic")
    
    try:
        import fastapi
        print("✅ fastapi instalado")
    except ImportError:
        missing.append("fastapi")
    
    try:
        import pydantic
        print("✅ pydantic instalado")
    except ImportError:
        missing.append("pydantic")
    
    if missing:
        print(f"\n❌ Dependências faltando: {', '.join(missing)}")
        print("Instale com:")
        for dep in missing:
            if dep == "anthropic":
                print(f"  pip install {dep}>=0.7.0")
            else:
                print(f"  pip install {dep}")
        return False
    
    return True

def check_env():
    """Verifica variáveis de ambiente"""
    load_dotenv()
    
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("❌ ANTHROPIC_API_KEY não encontrada no .env")
        print("Crie um arquivo .env com:")
        print("ANTHROPIC_API_KEY=sua_chave_aqui")
        return False
    
    print("✅ ANTHROPIC_API_KEY encontrada")
    return True

async def test_form_generation():
    """Testa a geração de formulários"""
    
    # Importar apenas se dependências estiverem ok
    try:
        from app import FormBuilderAgent
    except Exception as e:
        print(f"❌ Erro ao importar FormBuilderAgent: {e}")
        return False
    
    agent = FormBuilderAgent()
    
    test_cases = [
        {
            "name": "Avaliação de Desempenho",
            "prompt": "Criar um formulário para avaliação de desempenho trimestral de colaboradores.",
            "context": {"category": "RH", "department": "TI", "type": "approval_process"}
        },
        {
            "name": "Solicitação de Férias",
            "prompt": "Formulário para solicitação de férias com aprovação do gestor.",
            "context": {"category": "RH", "department": "Geral"}
        },
        {
            "name": "Feedback de Cliente",
            "prompt": "Formulário de feedback para clientes após atendimento.",
            "context": {"category": "Atendimento", "department": "SAC"}
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🧪 Teste {i}: {test_case['name']}")
        print("-" * 50)
        
        try:
            result = await agent.create_form_from_requirements(
                test_case["prompt"], 
                test_case["context"]
            )
            
            print("✅ Formulário gerado com sucesso!")
            
            # Verificar estrutura básica
            form_schema = result.get("form_schema", {})
            fields = form_schema.get("fields", [])
            
            print(f"📋 Nome: {form_schema.get('name', 'N/A')}")
            print(f"📝 Descrição: {form_schema.get('description', 'N/A')}")
            print(f"🔢 Campos: {len(fields)}")
            print(f"⏱️ Tempo estimado: {result.get('estimated_completion_time', 'N/A')} min")
            
            # Mostrar alguns campos
            if fields:
                print("\n📋 Primeiros campos:")
                for field in fields[:3]:
                    field_type = field.get('type', 'N/A')
                    required = any(v.get('type') == 'required' for v in field.get('validations', []))
                    req_mark = " *" if required else ""
                    print(f"  • {field.get('label', 'N/A')}{req_mark} ({field_type})")
            
            # Salvar resultado em arquivo
            filename = f"test_result_{i}_{test_case['name'].lower().replace(' ', '_')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"💾 Resultado salvo em: {filename}")
            
        except Exception as e:
            print(f"❌ Erro no teste: {str(e)}")
            return False
    
    return True

async def main():
    """Função principal do teste"""
    print("🚀 Iniciando testes do Form Builder Agent")
    print("=" * 60)
    
    # Verificar dependências
    print("\n1️⃣ Verificando dependências...")
    if not check_dependencies():
        return
    
    # Verificar ambiente
    print("\n2️⃣ Verificando variáveis de ambiente...")
    if not check_env():
        return
    
    # Testar geração de formulários
    print("\n3️⃣ Testando geração de formulários...")
    success = await test_form_generation()
    
    if success:
        print("\n🎉 Todos os testes passaram!")
        print("✅ Sua implementação está funcionando corretamente")
    else:
        print("\n❌ Alguns testes falharam")

if __name__ == "__main__":
    asyncio.run(main())