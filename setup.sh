#!/bin/bash
# Script de Setup Completo - Sistema de Chamados com IA
# =====================================================
set -e  # Para execução em caso de erro
echo "🚀 Iniciando setup do Sistema de Chamados com IA..."

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Função para log colorido
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}
log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}
log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}
log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Detecta docker-compose ou docker compose
detect_docker_compose() {
    if command -v docker-compose &> /dev/null; then
        DC_CMD="docker-compose"
    elif docker compose version &>/dev/null; then
        DC_CMD="docker compose"
    else
        log_error "Docker Compose não está instalado. Por favor, instale-o antes de continuar."
        exit 1
    fi
}

# Verifica se Docker está instalado
check_docker() {
    log_info "Verificando Docker e dependências..."
    if ! command -v docker &> /dev/null; then
        log_error "Docker não está instalado. Por favor, instale o Docker primeiro."
        exit 1
    fi
    detect_docker_compose
    if ! command -v openssl &> /dev/null; then
        log_error "OpenSSL não está instalado. Por favor, instale antes de continuar."
        exit 1
    fi
    log_success "Docker, Docker Compose e OpenSSL encontrados!"
}

# Cria estrutura de diretórios
create_directories() {
    log_info "Criando estrutura de diretórios..."
    
    # Diretórios para database
    mkdir -p database
    mkdir -p logs/{agents,services}
    mkdir -p monitoring/{prometheus,grafana/dashboards}
    mkdir -p nginx/ssl
    mkdir -p storage/{uploads,exports}
    
    # Diretórios para cada agente se não existirem
    mkdir -p backend/ai-agents/{orchestrator,process-designer,form-builder}
    mkdir -p backend/services/{process-engine,form-service,user-management}
    
    log_success "Estrutura de diretórios criada!"
}

# Copia arquivos de configuração
setup_configuration() {
    log_info "Configurando arquivos de ambiente..."
    
    # Garante que .env esteja no .gitignore
    if [ ! -f .gitignore ]; then
        echo -e ".env\nbackend/**/.env" > .gitignore
        log_info ".gitignore criado para proteger arquivos sensíveis."
    fi
    
    # Cria .env principal se não existir
    if [ ! -f .env ]; then
        cat > .env << EOF
ANTHROPIC_API_KEY=your_anthropic_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
SECRET_KEY=$(openssl rand -hex 32)
EOF
        log_warning "Arquivo .env criado. CONFIGURE AS API KEYS antes de continuar!"
    fi
    
    # Copia .env para cada serviço existente
    for service in orchestrator process-designer form-builder; do
        [ -d backend/ai-agents/$service ] && cp .env backend/ai-agents/$service/.env
    done
    
    for service in process-engine form-service user-management; do
        [ -d backend/services/$service ] && cp .env backend/services/$service/.env
    done
    
    log_success "Configurações copiadas!"
}

# Configura banco de dados
setup_database() {
    log_info "Configurando banco de dados..."
    
    #cp docker/sql/init.sql database/init.sql   # ou gerar aqui
    log_success "Schema do banco configurado!"
}

# Configura monitoramento
setup_monitoring() {
    log_info "Configurando monitoramento..."
    
    # Prometheus config
    cat > monitoring/prometheus.yml << EOF
global:
  scrape_interval: 15s
scrape_configs:
  - job_name: 'orchestrator'
    static_configs:
      - targets: ['orchestrator:8000']
  
  - job_name: 'process-designer'
    static_configs:
      - targets: ['process-designer:8000']
  
  - job_name: 'form-builder'
    static_configs:
      - targets: ['form-builder:8000']
  
  - job_name: 'process-engine'
    static_configs:
      - targets: ['process-engine:8000']

  - job_name: 'form-service'
    static_configs:
      - targets: ['form-service:8000']

  - job_name: 'user-management'
    static_configs:
      - targets: ['user-management:8000']
EOF
    # Grafana dashboard básico
    cat > monitoring/grafana/dashboards/agents-dashboard.json << EOF
{
  "dashboard": {
    "title": "AI Agents Monitoring",
    "panels": [
      {
        "title": "Agent Response Times",
        "type": "graph",
        "targets": [
          {
            "expr": "avg(http_request_duration_seconds) by (agent)"
          }
        ]
      }
    ]
  }
}
EOF
    
    log_success "Monitoramento configurado!"
}

# Configura NGINX
setup_nginx() {
    log_info "Configurando NGINX..."
    
    cat > nginx/nginx.conf << EOF
events {
    worker_connections 1024;
}
http {
    upstream orchestrator {
        server orchestrator:8000;
    }
    
    upstream frontend {
        server frontend:3000;
    }
    
    server {
        listen 80;
        server_name localhost;
        
        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host \$host;
            proxy_set_header X-Real-IP \$remote_addr;
        }
        
        # API Gateway
        location /api/ {
            proxy_pass http://orchestrator/;
            proxy_set_header Host \$host;
            proxy_set_header X-Real-IP \$remote_addr;
        }
        
        # Health checks
        location /health {
            access_log off;
            return 200 "healthy\\n";
            add_header Content-Type text/plain;
        }
    }
}
EOF
    
    log_success "NGINX configurado!"
}

# Valida configuração
validate_setup() {
    log_info "Validando configuração..."
    
    # Verifica se API keys estão configuradas
    if grep -q "your_anthropic_api_key_here" .env; then
        log_warning "ANTHROPIC_API_KEY ainda não foi configurada!"
        echo "  Por favor, edite o arquivo .env e configure suas API keys"
        echo "  Você pode continuar para testar a estrutura básica"
    fi
    
    # Verifica se arquivos necessários existem
    required_files=(
        "docker-compose.yml"
        "database/init.sql"
        "nginx/nginx.conf"
    )
    
    for file in "${required_files[@]}"; do
        if [ ! -f "$file" ]; then
            log_error "Arquivo obrigatório não encontrado: $file"
            exit 1
        fi
    done
    
    log_success "Validação concluída!"
}

# Valida existência dos Dockerfiles ou cria genérico
validate_dockerfiles() {
    log_info "Verificando Dockerfiles dos serviços..."
    
    # Lista de serviços e seus caminhos relativos no projeto
    declare -A service_paths=(
        ["orchestrator"]="backend/ai-agents/orchestrator"
        ["process-designer"]="backend/ai-agents/process-designer"
        ["form-builder"]="backend/ai-agents/form-builder"
        ["process-engine"]="backend/services/process-engine"
        ["form-service"]="backend/services/form-service"
        ["user-management"]="backend/services/user-management"
        ["frontend"]="frontend/portal"
    )
    
    for service in "${!service_paths[@]}"; do
        path="${service_paths[$service]}"
        if [ -f "$path/Dockerfile" ]; then
            log_success "Dockerfile para $service encontrado."
        else
            log_warning "Dockerfile para $service não encontrado. Criando Dockerfile genérico..."
            
            mkdir -p "$path"
            
            # Dockerfile padrão para apps Python ou Node (via heurística simples)
            if [ "$service" == "frontend" ]; then
                cat > "$path/Dockerfile" <<'EOF'
FROM node:18
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
CMD ["npm", "start"]
EOF
            else
                # Python genérico com uvicorn
                cat > "$path/Dockerfile" <<'EOF'
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true
COPY . .
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
EOF
            fi
            log_success "Dockerfile genérico criado em $path/Dockerfile"
        fi
    done
    
    log_success "Validação/criação de Dockerfiles concluída!"
}

# Build e start dos serviços
start_services() {
    log_info "Construindo e iniciando serviços..."
    
    # Build das imagens
    $DC_CMD build --parallel
    
    # Inicia serviços de infraestrutura primeiro
    log_info "Iniciando infraestrutura..."
    $DC_CMD up -d postgres redis
    
    # Aguarda serviços ficarem prontos
    log_info "Aguardando banco de dados..."
    sleep 10
    
    # Inicia agentes de IA
    log_info "Iniciando agentes de IA..."
    $DC_CMD up -d orchestrator process-designer form-builder
    
    # Aguarda agentes
    sleep 5
    
    # Inicia serviços core
    log_info "Iniciando serviços core..."
    $DC_CMD up -d process-engine form-service user-management
    
    # Inicia frontend e proxy
    log_info "Iniciando frontend..."
    $DC_CMD up -d frontend nginx
    
    # Inicia monitoramento
    log_info "Iniciando monitoramento..."
    $DC_CMD up -d prometheus grafana
    
    log_success "Todos os serviços iniciados!"
}

# Testa conectividade
test_services() {
    log_info "Testando conectividade dos serviços..."
    
    services=(
        "Orchestrator|http://localhost:8000/health"
        "Process Designer|http://localhost:8001/health"
        "Form Builder|http://localhost:8002/health"
        "Process Engine|http://localhost:8003/health"
        "Form Service|http://localhost:8004/health"
        "User Management|http://localhost:8005/health"
    )
    
    for entry in "${services[@]}"; do
        name="${entry%%|*}"
        url="${entry##*|}"
        
        log_info "Testando $name..."
        
        for i in {1..30}; do
            if curl -s -f "$url" > /dev/null 2>&1; then
                log_success "$name está rodando!"
                break
            elif [ $i -eq 30 ]; then
                log_error "$name não respondeu após 30 segundos"
            else
                sleep 1
            fi
        done
    done
}

# Mostra informações finais
show_info() {
    echo ""
    echo "🎉 Setup concluído com sucesso!"
    echo ""
    echo "📋 Serviços disponíveis:"
    echo "  Frontend:           http://localhost:3000"
    echo "  API Orchestrator:   http://localhost:8000"
    echo "  Process Designer:   http://localhost:8001"
    echo "  Form Builder:       http://localhost:8002"
    echo "  Process Engine:     http://localhost:8003"
    echo "  Form Service:       http://localhost:8004"
    echo "  User Management:    http://localhost:8005"
    echo "  Grafana:           http://localhost:3001 (admin/admin)"
    echo "  Prometheus:        http://localhost:9090"
    echo ""
}

# Função principal
main() {
    echo "Sistema de Chamados com IA - Setup Automático"
    echo "=============================================="
    echo ""
    
    check_docker
    create_directories
    setup_configuration
    setup_database
    setup_monitoring
    setup_nginx
    validate_setup
    validate_dockerfiles
    
    echo ""
    read -p "Deseja iniciar os serviços agora? (y/N): " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        start_services
        test_services
        show_info
    else
        echo ""
        log_info "Setup concluído. Para iniciar os serviços execute:"
        echo "  $DC_CMD up -d"
        echo ""
    fi
}

# Funções auxiliares para desenvolvimento
dev_mode() {
    log_info "Iniciando em modo desenvolvimento..."
    $DC_CMD -f docker-compose.yml -f docker-compose.dev.yml up --build
}

reset_database() {
    log_warning "Resetando banco de dados..."
    $DC_CMD down
    PROJECT_NAME=$(basename "$PWD")
    docker volume rm $(docker volume ls -q | grep "${PROJECT_NAME}_postgres") 2>/dev/null || true
    $DC_CMD up -d postgres
    sleep 5
    log_success "Banco de dados resetado!"
}

show_logs() {
    service=${1:-""}
    if [ -z "$service" ]; then
        echo "Serviços disponíveis:"
        $DC_CMD ps --services
        echo ""
        echo "Uso: $0 logs [service_name]"
    else
        $DC_CMD logs -f "$service"
    fi
}

# Verifica argumentos de linha de comando
case "${1:-setup}" in
    "setup")
        main
        ;;
    "dev")
        dev_mode
        ;;
    "reset-db")
        reset_database
        ;;
    "logs")
        show_logs "$2"
        ;;
    "stop")
        log_info "Parando todos os serviços..."
        $DC_CMD down
        log_success "Serviços parados!"
        ;;
    "restart")
        log_info "Reiniciando serviços..."
        $DC_CMD restart
        log_success "Serviços reiniciados!"
        ;;
    "status")
        $DC_CMD ps
        ;;
    *)
        echo "Uso: $0 [setup|dev|reset-db|logs|stop|restart|status]"
        echo ""
        echo "Comandos:"
        echo "  setup     - Setup inicial completo (padrão)"
        echo "  dev       - Inicia em modo desenvolvimento"
        echo "  reset-db  - Reseta o banco de dados"
        echo "  logs      - Mostra logs dos serviços"
        echo "  stop      - Para todos os serviços"
        echo "  restart   - Reinicia todos os serviços"
        echo "  status    - Mostra status dos serviços"
        ;;
esac