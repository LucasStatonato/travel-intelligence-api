# Travel Intelligence API

API desenvolvida com Python e FastAPI para consulta e análise inteligente de viagens.

## Status

Em desenvolvimento.

## Funcionalidades atuais

- Estrutura modular com FastAPI
- Versionamento da API
- Health check
- Busca de cidades e localidades
- Filtros por país e estado na busca de localidades e na previsão
- Consulta de condições climáticas atuais
- Previsão diária de até 16 dias
- Previsão pelo ID de uma localidade
- Análise do período da viagem com previsão diária e indicação das datas sem cobertura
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
| GET | `/api/v1/weather/{location_id}` | Consulta de clima pelo ID da localidade |
| GET | `/api/v1/trips/assessment` | Análise da previsão no período de uma viagem |
| GET | `/docs` | Documentação Swagger |
| GET | `/redoc` | Documentação ReDoc |

## Estrutura atual

```text
app/
├── api/
│   ├── routes/
│   │   ├── health.py
│   │   ├── locations.py
│   │   ├── root.py
│   │   ├── trips.py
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
│   ├── trip.py
│   └── weather.py
├── services/
│   ├── location.py
│   ├── trip.py
│   └── weather.py
└── main.py
```

## Tecnologias

- Python
- FastAPI
- Uvicorn


## Exemplos de consulta

```http
GET /api/v1/locations/search?name=Olimpia&limit=5
GET /api/v1/weather?city=Olimpia&forecast_days=7
GET /api/v1/locations/search?name=Palmas&country_code=BR&state=Tocantins
GET /api/v1/weather?city=Paris&country_code=US&state=Texas&forecast_days=7
```

`country_code` e `state` são opcionais e podem ser usados juntos. Informe o código do país com duas letras, como `BR`, e o nome do estado ou da região administrativa, como `São Paulo`. Quando a busca não encontra uma localidade com os filtros informados, a API retorna HTTP 404.

## Exemplo de resposta da busca

```json
{
  "query": "Olimpia",
  "total": 1,
  "results": [
    {
      "id": 3455923,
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
```

## Demonstração no Swagger

Abra `/docs` com a API em execução e teste este fluxo com as datas disponíveis no momento da consulta.

1. Em `/api/v1/locations/search`, pesquise `name=Olimpia&country_code=BR&state=São Paulo` e copie o `id` do resultado.
2. Em `/api/v1/weather/{location_id}`, use o ID da busca e `forecast_days=7`. Copie a primeira data em `daily`.
3. Em `/api/v1/trips/assessment`, use o mesmo `location_id`, a data copiada em `start_date` e, em `end_date`, uma data alguns dias depois.

As datas são inclusivas e seguem o fuso horário do destino. A resposta mostra os dias disponíveis em `daily`, os intervalos sem previsão em `missing_periods` e as melhores datas em `best_days`. O critério é a menor probabilidade máxima diária de precipitação entre os dias disponíveis, incluindo empates. `coverage` pode ser `full`, `partial` ou `none`.

A análise usa o horizonte de até 16 dias da previsão. Datas passadas ou além desse horizonte aparecem como períodos sem cobertura. A API responde `422` a datas inválidas ou invertidas, `404` quando o ID não existe e `503` quando a integração estiver indisponível.

## Integrações externas

- Open-Meteo Geocoding API: pesquisa de cidades e coordenadas
- Open-Meteo Forecast API: condições atuais e previsão diária

## Limitações atuais

- Quando há vários resultados após a busca, a consulta meteorológica usa o primeiro.
- As informações dependem da disponibilidade das APIs externas.

## Como executar

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Com a API em execução, acesse a [documentação Swagger](http://127.0.0.1:8000/docs).

## Testes

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

O GitHub Actions roda a mesma suíte em pushes e pull requests. Os testes simulam a Open-Meteo e dispensam acesso à rede.

## Empacotamento para publicação

```powershell
docker build -t travel-intelligence-api .
docker run --rm -p 8000:8000 travel-intelligence-api
```

A imagem serve a API e o Swagger na porta `8000`. Use `/api/v1/health` para verificar a aplicação após o deploy.
