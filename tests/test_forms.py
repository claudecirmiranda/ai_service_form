"""
Teste integrado completo do pipeline Form Builder Service
Cobre endpoints: health, forms, tickets, submissão de formulários e progressão de tickets
"""

import requests
import uuid
from datetime import datetime

BASE_URL = "http://localhost:8003"

# IDs de teste fornecidos
TEST_USER_ID = "6f8c2c5d-00b8-49b6-a45d-4ed85953cf10"
TEST_TICKET_ID = "6f27b07d-f3da-4952-b3c9-284a3c6d7cdc"
TEST_CATEGORY_ID = "f5360b50-7fb8-4a3f-a0ab-767363a3211a"
TEST_FORM_ID = "fde053db-d42c-4a00-a8e1-9fac9e954223"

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

    # --- Recuperação de formulário ---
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
                "category_id": TEST_CATEGORY_ID,
                "requester_id": TEST_USER_ID,
                "form_id": form_id,
                "priority": "high",
                "status": "open"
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

    # --- Progressão de ticket ---
    def test_ticket_progression(self, ticket_id, action, new_status=None, comments=None):
        self.log(f"Atualizando ticket {ticket_id} -> action: {action}, new_status: {new_status}")
        try:
            payload = {
                "action": action,
                "performed_by": TEST_USER_ID,
                "comments": comments,
                "new_status": new_status
            }
            response = self.session.post(f"{BASE_URL}/tickets/{ticket_id}/progress", json=payload)
            if response.status_code == 200:
                result = response.json()
                self.log(f"Progressão registrada: status atual {result.get('new_status')}")
                return result
            else:
                self.log(f"Erro HTTP: {response.status_code}", "ERROR")
        except Exception as e:
            self.log(f"Erro na progressão do ticket: {e}", "ERROR")
        return None

    def test_ticket_history(self, ticket_id):
        self.log(f"Recuperando histórico do ticket {ticket_id}...")
        try:
            response = self.session.get(f"{BASE_URL}/tickets/{ticket_id}/progressions")

            self.log(f"HTTP Status Code: {response.status_code}")

            # Log do conteúdo bruto
            self.log(f"Conteúdo retornado: {response.text}")

            if response.status_code == 200:
                history = response.json()
                self.log(f"Entradas no histórico: {len(history)}")
                for h in history:
                    self.log(f"  - {h.get('action')} | {h.get('new_status')} | {h.get('comments')}")
                return history

            self.log(f"Erro HTTP: {response.status_code}", "ERROR")
        except Exception as e:
            self.log(f"Erro ao recuperar histórico: {e}", "ERROR")

        return []

    # --- Dados de teste ---
    def generate_test_submission(self):
        return {
            "name": "João da Silva",
            "employee_id": "12345",
            "department": "TI",
            "start_date": "2025-10-01",
            "end_date": "2025-10-10",
            "reason": "Férias anuais"
        }

    # --- Pipeline completo incluindo progressão ---
    def test_full_pipeline(self):
        self.log("=== INICIANDO TESTE COMPLETO DO PIPELINE ===")
        results = {}

        # 1. Health
        results["health"] = self.test_health()
        if not results["health"]:
            self.log("Health check falhou - abortando teste", "ERROR")
            return results

        # 2. Recuperar formulário
        form_schema = self.test_form_retrieval(TEST_FORM_ID)
        results["form_retrieval"] = form_schema is not None
        if not form_schema:
            self.log("Falha na recuperação do formulário - abortando teste", "ERROR")
            return results

        # 3. Validação de dados
        submission_data = self.generate_test_submission()
        valid_result = self.test_form_validation(TEST_FORM_ID, submission_data)
        results["validation"] = valid_result and valid_result.get("success", False)

        # 4. Criação de ticket
        ticket_id = self.test_ticket_creation(TEST_FORM_ID)
        results["ticket_creation"] = ticket_id is not None
        if not ticket_id:
            self.log("Falha na criação do ticket - abortando teste", "ERROR")
            return results

        # 5. Submissão de formulário
        results["form_submission"] = self.test_form_submission(ticket_id, submission_data)

        # 6. Progressão do ticket (vários status)
        results["progress_open"] = self.test_ticket_progression(ticket_id, action="start", new_status="in_progress") is not None
        results["progress_waiting"] = self.test_ticket_progression(ticket_id, action="await_response", new_status="waiting") is not None
        results["progress_close"] = self.test_ticket_progression(ticket_id, action="resolve", new_status="closed") is not None

        # 7. Histórico final
        results["history"] = len(self.test_ticket_history(ticket_id)) > 0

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
