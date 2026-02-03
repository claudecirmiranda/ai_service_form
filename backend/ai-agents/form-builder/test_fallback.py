"""
Teste simples que evita problemas de serialização JSON
"""

import asyncio
import json
from enum import Enum

# Função auxiliar para serialização
def serialize_for_json(obj):
    """Converte objetos para formato JSON serializable"""
    if isinstance(obj, dict):
        return {key: serialize_for_json(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [serialize_for_json(item) for item in obj]
    elif isinstance(obj, Enum):
        return obj.value
    elif hasattr(obj, 'dict'):  # Pydantic models
        return serialize_for_json(obj.dict())
    elif hasattr(obj, '__dict__'):
        return serialize_for_json(obj.__dict__)
    else:
        return obj

async def test_form_generation_simple():
    """
    Teste simples que não falha na serialização
    """
    print("🚀 Iniciando teste simples do Form Builder")
    print("=" * 50)
    
    # Importar apenas quando necessário
    try:
        from app import FormBuilderAgent
    except ImportError:
        print("❌ Erro: Não foi possível importar FormBuilderAgent")
        print("Certifique-se de ter o arquivo form_builder_http_fallback.py")
        return
    
    agent = FormBuilderAgent()
    
    test_cases = [
        {
            "name": "Avaliação de Desempenho",
            "prompt": "Criar um formulário para avaliação de desempenho trimestral de colaboradores.",
            "context": {"category": "RH", "department": "TI"}
        },
        {
            "name": "Solicitação de Férias", 
            "prompt": "Formulário para solicitação de férias com aprovação do gestor.",
            "context": {"category": "RH", "department": "Geral"}
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🧪 Teste {i}: {test_case['name']}")
        print("-" * 40)
        
        try:
            result = await agent.create_form_from_requirements(
                test_case["prompt"], 
                test_case["context"]
            )
            
            print("✅ Formulário gerado com sucesso!")
            
            # Acessar dados de forma segura
            form_schema = result.get("form_schema", {})
            fields = form_schema.get("fields", [])
            
            print(f"📋 Nome: {form_schema.get('name', 'N/A')}")
            print(f"📝 Descrição: {form_schema.get('description', 'N/A')}")
            print(f"🔢 Número de campos: {len(fields)}")
            print(f"⏱️ Tempo estimado: {result.get('estimated_completion_time', 'N/A')} min")
            
            # Mostrar campos sem problemas de enum
            if fields:
                print("\n📋 Campos do formulário:")
                for j, field in enumerate(fields[:5], 1):
                    label = field.get('label', f'Campo {j}')
                    field_type = field.get('type', 'text')
                    
                    # Lidar com enum ou string
                    if hasattr(field_type, 'value'):
                        field_type_str = field_type.value
                    else:
                        field_type_str = str(field_type)
                    
                    # Verificar se é obrigatório
                    validations = field.get('validations', [])
                    required = any(v.get('type') == 'required' for v in validations)
                    req_mark = " *" if required else ""
                    
                    print(f"  {j}. {label}{req_mark} ({field_type_str})")
            
            # Salvar resultado de forma segura
            try:
                # Serializar para JSON de forma segura
                serializable_result = serialize_for_json(result)
                
                filename = f"test_result_{i}_{test_case['name'].lower().replace(' ', '_')}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(serializable_result, f, indent=2, ensure_ascii=False)
                print(f"💾 Resultado salvo em: {filename}")
                
            except Exception as save_error:
                print(f"⚠️ Erro ao salvar arquivo: {save_error}")
                print("💾 Resultado não foi salvo, mas o teste funcionou!")
            
        except Exception as e:
            print(f"❌ Erro no teste: {str(e)}")
            import traceback
            traceback.print_exc()
    
    print("\n🎉 Teste concluído!")

if __name__ == "__main__":
    asyncio.run(test_form_generation_simple())