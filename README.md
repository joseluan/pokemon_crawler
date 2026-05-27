# 🎮 Poké-Crawler

Crawler assíncrono e orquestrado para extrair dados de Pokémon da [Bulbapedia](https://bulbapedia.bulbagarden.net), com Apache Airflow para agendamento e Docker para portabilidade total.


## 🚀 Como Rodar

### Pré-requisitos
- Docker Desktop (ou Docker Engine + Docker Compose v2)
- 4 GB de RAM disponível (recomendado para o stack Airflow completo)

### Inicialização (primeira vez)

cp .env.example .env
# Edite .env: gere uma Fernet key e ajuste o AIRFLOW_UID
docker compose build
docker compose up -d
```

### Acessar a UI
- **Airflow**: http://localhost:8080 (admin / admin)
- **Flower** (monitor Celery): http://localhost:5555



### Parar o ambiente

```bash
make down        # Para os containers (mantém dados)
make clean       # Para e remove tudo (inclusive volumes)
```
