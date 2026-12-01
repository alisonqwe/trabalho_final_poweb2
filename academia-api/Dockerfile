# Imagem base: Python enxuto, na mesma versão usada no desenvolvimento.
FROM python:3.14-slim

# Não gera arquivos .pyc e não guarda a saída em buffer (os logs aparecem na hora).
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primeiro só o requirements.txt: se as dependências não mudaram, o Docker
# reaproveita esta camada e o build fica bem mais rápido.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Depois o código da aplicação e as migrações.
COPY app ./app
COPY migrations ./migrations
COPY alembic.ini .
COPY criar_usuario_interno.py .

# Usuário comum (sem poderes de root).
RUN useradd --create-home usuario
USER usuario

EXPOSE 8000

# Sem --reload: isso é só para desenvolvimento.
CMD ["uvicorn", "app.main:aplicacao", "--host", "0.0.0.0", "--port", "8000", "--root-path", "/api"]