# ============================================================
# Imagem customizada do Apache Airflow para o Poké-Crawler
# Base: Apache Airflow 2.9 com Python 3.11
# ============================================================
FROM apache/airflow:2.9.3-python3.11

# Metadados
LABEL maintainer="poke-crawler"
LABEL description="Airflow + Poké-Crawler dependencies"

# Usuário root para instalar dependências do sistema
USER root

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libxml2-dev \
    libxslt1-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Volta para o usuário airflow (segurança)
USER airflow

# Instala dependências Python do crawler
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Cria diretórios de dados com permissões corretas
RUN mkdir -p /opt/airflow/data /opt/airflow/images

# Copia o módulo do crawler para dentro da imagem
COPY crawler/ /opt/airflow/crawler/
