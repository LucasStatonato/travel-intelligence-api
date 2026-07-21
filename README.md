# Travel Intelligence API

API desenvolvida com Python e FastAPI para consulta e análise inteligente de viagens.

## Status

Em desenvolvimento.

## Funcionalidades atuais

- Estrutura modular com FastAPI
- Versionamento da API
- Health check
- Busca de cidades e localidades
- Integração com a Open-Meteo Geocoding API
- Validação de parâmetros
- Tratamento de falhas externas
- Schemas de resposta com Pydantic
- Documentação Swagger e ReDoc


## Endpoints atuais

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/api/v1/` | Informações da aplicação |
| GET | `/api/v1/health` | Verificação de saúde |
| GET | `/api/v1/locations/search` | Pesquisa de localidades |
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


## Exemplo de busca

-- http
GET /api/v1/locations/search?name=Olimpia&limit=5

## Exemplo de resposta:
{
  "query": "Olimpia",
  "total": 1,
  "results": [
    {
      "id": 3454847,
      "name": "Olímpia",
      "latitude": -20.73722,
      "longitude": -48.91472,
      "country": "Brazil",
      "country_code": "BR",
      "state": "São Paulo",
      "timezone": "America/Sao_Paulo",
      "population": 50000
    }
  ]
}

## Integrações externas

- Open-Meteo Geocoding API: pesquisa de cidades e coordenadas

## Como executar

### Criar o ambiente virtual

```powershell
python -m venv .venv