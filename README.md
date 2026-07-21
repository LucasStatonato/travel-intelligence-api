# Travel Intelligence API

API desenvolvida com Python e FastAPI para consulta e análise inteligente de viagens.

## Status

Em desenvolvimento.

## Funcionalidades atuais

- Estrutura modular com FastAPI
- Versionamento de API
- Endpoint principal
- Health check
- Schemas de resposta com Pydantic
- Documentação Swagger automática


## Endpoints atuais

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/api/v1/` | Informações da aplicação |
| GET | `/api/v1/health` | Verificação de saúde |
| GET | `/docs` | Documentação Swagger |
| GET | `/redoc` | Documentação ReDoc |


## Estrutura atual

app/
├── api/
│   ├── routes/
│   │   ├── health.py
│   │   └── root.py
│   └── router.py
├── core/
│   └── config.py
├── schemas/
│   └── health.py
└── main.py

## Tecnologias

- Python
- FastAPI
- Uvicorn

## Como executar

### Criar o ambiente virtual

```powershell
python -m venv .venv