FROM python:3.11-slim

WORKDIR /app

# Instala dependências do sistema (necessário para algumas libs como psycopg2)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copia e instala as dependências do Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante da aplicação
COPY . .

# Usa o app.py que já chama o uvicorn na porta 8002
CMD ["python", "app.py"]
