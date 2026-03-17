# Stage 1: Builder
FROM python:3.12-slim AS builder

ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Instala dependências
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Stage 2: Final
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Criar usuário não-root por segurança
RUN adduser --disabled-password --gecos "" appuser

# 1. Copiar dependências do builder
# Usar o prefixo /install é mais limpo que copiar a pasta site-packages inteira manualmente
COPY --from=builder /install /usr/local

# 2. Copiar o Código Fonte seguindo sua estrutura
# Copiamos apenas o necessário, ignorando __pycache__ via .dockerignore (recomendado)
COPY main.py .
COPY agents/ ./agents/

# Ajustar permissões
RUN chown -R appuser:appuser /app

# Configurar o PYTHONPATH para garantir que o módulo 'agents' seja importado corretamente
ENV PYTHONPATH=/app

EXPOSE 8080
USER appuser

# Ajustado para rodar o main.py diretamente. 
# Se for FastAPI/Uvicorn, o comando é 'main:app'. 
# Se for um script simples, use: CMD ["python", "main.py"]
CMD exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}