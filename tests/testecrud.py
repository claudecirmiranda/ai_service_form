"""
Teste integrado completo do pipeline Form Builder Service
Cobre todos os endpoints do app: health, forms, tickets e submissão de formulários
"""

import requests
import uuid
import time
from datetime import datetime

BASE_URL = "http://localhost:8003"

class FormBuilderTester:
    def __init__(self):
        self.session = requests.Session()
        self.created_forms = []
        self.created_tickets = []

    def log(self, message, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")

    # --- Health Check ---
    def test_health(self):
        self.log("Testando health check...")
        try:
            response = self.session.get(f"{BASE_URL}/health")
            data = response.json()
            self.log(f"Status: {response.status_code}")
            self.log(f"Service: {data.get('service')}")
            return response.status_code == 200
        except Exception as e:
            self.log(f"Erro no health check: {e}", "ERROR")
            return False

    # --- Criação de formulário via Agent e persistência ---
    def test_form_from_agent(self):
        self.log("Executando /execute no Agent para gerar formulário...")
        try:
            agent_payload = {
                                "task": "Gerar um formulário para cadastro de incidentes.",
                                "parameters": {
                                    "category": "RH",
                                    "department": "TI",
                                    "type": "approval_process"
                                },
                                "metadata": {
                                    "expected_agents": ["process-designer", "form-builder"]
                                }
                            }
            response = self.session.post("http://localhost:8002/execute", json=agent_payload, timeout=30)
            if response.status_code != 200:
                self.log(f"Falha ao executar Agent: {response.status_code} {response.text}", "ERROR")
                return None, None

            data = response.json()
            if not data.get("success"):
                self.log(f"Agent retornou erro: {data}", "ERROR")
                return None, None

            form_schema = data["result"]["form_schema"]
            self.log(f"Formulário gerado pelo Agent: {form_schema.get('name')} (ID: {form_schema.get('id')})")

            # Adiciona o campo obrigatório para persistência
            form_schema["created_by"] = "25f4f8eb-ff36-4564-9144-3dc2880fb058"

            # Agora envia para o Form Builder
            fb_response = requests.post(f"{BASE_URL}/forms/from-agent", json=form_schema)
            if fb_response.status_code != 200:
                print("Erro ao criar formulário:", fb_response.status_code, fb_response.text)
            else:
                print("Formulário criado com sucesso:", fb_response.json())

            fb_data = fb_response.json()
            if not fb_data.get("success"):
                self.log(f"Erro no Form Builder: {fb_data}", "ERROR")
                return form_schema, None

            form_id = fb_data["form"]["id"]
            self.created_forms.append(form_id)
            self.log(f"Formulário persistido com sucesso: {fb_data['form']['name']} (ID: {form_id})")
            return form_schema, form_id

        except Exception as e:
            self.log(f"Erro ao criar formulário via Agent/Form Builder: {e}", "ERROR")
            return None, None

    # --- Recuperação do schema ---
    def test_form_retrieval(self, form_id):
        self.log(f"Recuperando schema do formulário {form_id}...")
        try:
            response = self.session.get(f"{BASE_URL}/forms/{form_id}/schema")
            if response.status_code == 200:
                schema = response.json()
                self.log(f"Schema recuperado: {schema.get('name')}")
                return schema
            self.log(f"Erro HTTP: {response.status_code}", "ERROR")
        except Exception as e:
            self.log(f"Erro na recuperação do schema: {e}", "ERROR")
        return None

    # --- Validação de dados ---
    def test_form_validation(self, form_id, submission_data):
        self.log(f"Validando dados do formulário {form_id}...")
        try:
            response = self.session.post(f"{BASE_URL}/forms/{form_id}/validate", json=submission_data)
            if response.status_code == 200:
                result = response.json()
                self.log(f"Validação: {'Passou' if result.get('success') else 'Falhou'}")
                return result
            self.log(f"Erro HTTP: {response.status_code}", "ERROR")
        except Exception as e:
            self.log(f"Erro na validação: {e}", "ERROR")
        return None

    # --- Criação de ticket ---
    def test_ticket_creation(self, form_id):
        self.log("Criando ticket...")
        try:
            payload = {
                "title": "Ticket de Teste Integrado",
                "description": "Criado durante teste do pipeline",
                "category_id": "0b206ba5-1783-46d9-9de2-5c1befe9bc8e", # buscar do banco
                "requester_id": "25f4f8eb-ff36-4564-9144-3dc2880fb058", # buscar do banco ou sessão
                "form_id": form_id,
                "priority": "high",
                "status": "pending_form"
            }
            response = self.session.post(f"{BASE_URL}/tickets/", json=payload)
            if response.status_code == 200:
                data = response.json()
                ticket_id = data.get("id")
                ticket_number = data.get("ticket_number")
                self.created_tickets.append(ticket_id)
                self.log(f"Ticket criado: {ticket_number} (ID: {ticket_id})")
                return ticket_id
            self.log(f"Erro HTTP: {response.status_code}", "ERROR")
        except Exception as e:
            self.log(f"Erro na criação de ticket: {e}", "ERROR")
        return None

    # --- Submissão de formulário ---
    def test_form_submission(self, ticket_id, submission_data):
        self.log(f"Submetendo formulário para ticket {ticket_id}...")
        try:
            response = self.session.post(f"{BASE_URL}/tickets/{ticket_id}/submit-form", json=submission_data)
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    self.log(f"Formulário submetido com sucesso! Ticket: {result.get('ticket_number')}")
                    return True
                else:
                    self.log(f"Falha na submissão: {result.get('errors')}", "ERROR")
            else:
                self.log(f"Erro HTTP: {response.status_code}", "ERROR")
        except Exception as e:
            self.log(f"Erro na submissão: {e}", "ERROR")
        return False

    # --- Geração de dados de teste ---
    def generate_test_data(self, form_schema):
        valid_data = {}
        invalid_data = {}
        for field in form_schema.get("fields", []):
            name = field.get("name")
            ftype = field.get("type")
            required = any(v.get("type") == "required" for v in field.get("validations", []))
            # dados válidos
            if ftype == "text":
                valid_data[name] = "Teste válido"
            elif ftype == "email":
                valid_data[name] = "teste@exemplo.com"
            elif ftype == "textarea":
                valid_data[name] = "Descrição detalhada"
            else:
                valid_data[name] = "valor_teste"
            # dados inválidos
            invalid_data[name] = "" if required else valid_data[name]
        return {"valid": valid_data, "invalid": invalid_data}

    # --- Pipeline completo ---
    def test_full_pipeline(self):
        self.log("=== INICIANDO TESTE COMPLETO DO PIPELINE ===")
        results = {}

        # 1. Health
        results["health"] = self.test_health()
        if not results["health"]:
            self.log("Health check falhou - abortando teste", "ERROR")
            return results

        # 2. Criar formulário via Agent
        form_schema, form_id = self.test_form_from_agent()
        results["form_creation"] = form_id is not None
        if not form_id:
            self.log("Falha na criação do formulário - abortando teste", "ERROR")
            return results

        # 3. Recuperar schema
        retrieved_schema = self.test_form_retrieval(form_id)
        results["form_retrieval"] = retrieved_schema is not None

        # 4. Gerar dados de teste
        test_data = self.generate_test_data(form_schema)

        # 5. Validação com dados válidos
        valid_result = self.test_form_validation(form_id, test_data["valid"])
        results["validation_valid"] = valid_result and valid_result.get("success", False)

        # 6. Validação com dados inválidos
        invalid_result = self.test_form_validation(form_id, test_data["invalid"])
        results["validation_invalid"] = invalid_result and not invalid_result.get("success", True)

        # 7. Criação de ticket
        ticket_id = self.test_ticket_creation(form_id)
        results["ticket_creation"] = ticket_id is not None

        # 8. Submissão de formulário
        if ticket_id:
            results["form_submission"] = self.test_form_submission(ticket_id, test_data["valid"])

        return results

    # --- Resumo ---
    def print_summary(self, results):
        self.log("=== RESUMO DOS TESTES ===")
        total = len(results)
        passed = sum(1 for v in results.values() if v)
        self.log(f"Total de testes: {total}")
        self.log(f"Testes passaram: {passed}")
        self.log(f"Taxa de sucesso: {(passed/total)*100:.1f}%")
        for name, res in results.items():
            status = "✅ PASSOU" if res else "❌ FALHOU"
            print(f"{name:<20}: {status}")
        if passed == total:
            self.log("🎉 Todos os testes passaram!")
        elif passed >= total * 0.8:
            self.log("✅ Maioria dos testes passou")
        else:
            self.log("⚠️ Muitos testes falharam")

    # --- Cleanup ---
    def cleanup(self):
        self.log("Limpando recursos criados...")
        self.log(f"Formulários criados: {len(self.created_forms)}")
        self.log(f"Tickets criados: {len(self.created_tickets)}")
        # DELETE endpoints não implementados

def main():
    tester = FormBuilderTester()
    try:
        results = tester.test_full_pipeline()
        tester.print_summary(results)
    except KeyboardInterrupt:
        tester.log("Teste interrompido pelo usuário", "WARN")
    except Exception as e:
        tester.log(f"Erro durante o teste: {e}", "ERROR")
    finally:
        tester.cleanup()

if __name__ == "__main__":
    main()
