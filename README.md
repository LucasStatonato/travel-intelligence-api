# Travel Intelligence API

API desenvolvida com Python e FastAPI para consulta e análise inteligente de viagens.

## Status

Em desenvolvimento.

## Funcionalidades atuais

- Estrutura modular com FastAPI
- Versionamento da API
- Health check
- Busca de cidades e localidades
- Consulta de condições climáticas atuais
- Previsão diária de até 16 dias
- Integração com Open-Meteo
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
| GET | `/api/v1/weather` | Consulta de clima por cidade |
| GET | `/docs` | Documentação Swagger |
| GET | `/redoc` | Documentação ReDoc |

## Estrutura atual

app/
├── api/
│   ├── routes/
│   │   ├── health.py
│   │   ├── locations.py
│   │   ├── root.py
│   │   └── weather.py
│   └── router.py
├── clients/
│   ├── open_meteo_geocoding.py
│   └── open_meteo_weather.py
├── core/
│   ├── config.py
│   └── exceptions.py
├── schemas/
│   ├── health.py
│   ├── location.py
│   └── weather.py
├── services/
│   ├── location.py
│   └── weather.py
└── main.py

## Tecnologias

- Python
- FastAPI
- Uvicorn


## Exemplo de busca

-- http
GET /api/v1/locations/search?name=Olimpia&limit=5

-- consultar previsão tempo:
GET /api/v1/weather?city=Olimpia&forecast_days=7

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

## Limitações atuais

- A consulta meteorológica utiliza o primeiro resultado encontrado para a cidade.
- Cidades com nomes duplicados ainda não podem ser filtradas por estado ou país.
- As informações dependem da disponibilidade das APIs externas.

## Como executar

### Criar o ambiente virtual

```powershell
python -m venv .venv