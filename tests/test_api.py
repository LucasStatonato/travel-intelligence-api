from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

import httpx

from app.main import app


class TravelIntelligenceApiTests(IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.requests = []
        self.location = {
            "id": 3455923,
            "name": "Olímpia",
            "latitude": -20.73722,
            "longitude": -48.91472,
            "country": "Brasil",
            "country_code": "BR",
            "admin1": "São Paulo",
            "timezone": "America/Sao_Paulo",
        }
        self.daily_dates = ["2026-12-01"]
        self.rain_probabilities = [10]
        self.forecast_status = 200
        upstream = httpx.MockTransport(self.respond_to_open_meteo)
        transport_patch = patch.object(
            httpx.AsyncHTTPTransport,
            "handle_async_request",
            new=upstream.handle_async_request,
        )
        transport_patch.start()
        self.addCleanup(transport_patch.stop)
        self.client = await self.enterAsyncContext(
            httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")
        )

    def respond_to_open_meteo(self, request):
        self.requests.append(request)
        if request.url.path == "/v1/search":
            return httpx.Response(200, json={"results": [self.location]})
        if request.url.path == "/v1/get":
            if request.url.params["id"] == str(self.location["id"]):
                return httpx.Response(200, json=self.location)
            return httpx.Response(400, json={"error": True, "reason": "ID does not exist"})

        self.assertEqual(request.url.path, "/v1/forecast")
        days = len(self.daily_dates)
        forecast = {
            "daily": {
                "time": self.daily_dates,
                "weather_code": [1] * days,
                "temperature_2m_min": [20] * days,
                "temperature_2m_max": [28] * days,
                "precipitation_probability_max": self.rain_probabilities,
                "precipitation_sum": [0] * days,
                "wind_speed_10m_max": [8] * days,
            },
        }
        if "current" in request.url.params:
            forecast["current"] = {
                "time": "2026-12-01T12:00",
                "temperature_2m": 27,
                "apparent_temperature": 28,
                "relative_humidity_2m": 65,
                "precipitation": 0,
                "weather_code": 1,
                "wind_speed_10m": 5,
            }
        return httpx.Response(self.forecast_status, json=forecast)

    async def test_search_without_filters_keeps_original_query_and_limit(self):
        response = await self.client.get(
            "/api/v1/locations/search", params={"name": "Olimpia", "limit": 5}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["query"], "Olimpia")
        params = self.requests[0].url.params
        self.assertEqual(params["name"], "Olimpia")
        self.assertEqual(params["count"], "5")
        self.assertNotIn("countryCode", params)

    async def test_search_filters_by_country(self):
        response = await self.client.get(
            "/api/v1/locations/search", params={"name": "Olimpia", "country_code": "br"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["results"][0]["country_code"], "BR")
        self.assertEqual(self.requests[0].url.params["countryCode"], "BR")

    async def test_forecast_uses_coordinates_from_filtered_search(self):
        response = await self.client.get(
            "/api/v1/weather",
            params={
                "city": "Olimpia",
                "state": "  sao paulo  ",
                "country_code": "BR",
                "forecast_days": 1,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["location"]["state"], "São Paulo")
        search, forecast = (request.url.params for request in self.requests)
        self.assertEqual(search["name"], "Olimpia, sao paulo")
        self.assertEqual(search["countryCode"], "BR")
        self.assertEqual(float(forecast["latitude"]), self.location["latitude"])
        self.assertEqual(float(forecast["longitude"]), self.location["longitude"])
        self.assertEqual(forecast["forecast_days"], "1")

    async def test_forecast_returns_404_when_result_is_in_another_state(self):
        response = await self.client.get(
            "/api/v1/weather", params={"city": "Olimpia", "state": "Paraná"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["error"], "location_not_found")
        self.assertEqual(len(self.requests), 1)

    async def test_both_endpoints_reject_invalid_filters_before_searching(self):
        for path, city_parameter in [
            ("/api/v1/locations/search", "name"),
            ("/api/v1/weather", "city"),
        ]:
            for field, value in [("country_code", "BRA"), ("state", "  "), ("state", "SP, BR")]:
                with self.subTest(path=path, field=field, value=value):
                    response = await self.client.get(
                        path, params={city_parameter: "Olimpia", field: value}
                    )
                    self.assertEqual(response.status_code, 422)
                    self.assertEqual(response.json()["detail"][0]["loc"], ["query", field])

        self.assertEqual(self.requests, [])

    async def test_forecast_resolves_exact_location_by_id(self):
        response = await self.client.get("/api/v1/weather/3455923", params={"forecast_days": 1})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["location"]["name"], "Olímpia")
        lookup, forecast = self.requests
        self.assertEqual(lookup.url.path, "/v1/get")
        self.assertEqual(lookup.url.params["id"], "3455923")
        self.assertEqual(forecast.url.params["timezone"], "America/Sao_Paulo")
        self.assertEqual(forecast.url.params["forecast_days"], "1")

    async def get_assessment(self, start_date, end_date, *, location_id=3455923):
        return await self.client.get(
            "/api/v1/trips/assessment",
            params={"location_id": location_id, "start_date": start_date, "end_date": end_date},
        )

    async def test_assessment_ranks_tied_days_with_full_coverage(self):
        self.daily_dates = ["2026-12-01", "2026-12-02", "2026-12-03"]
        self.rain_probabilities = [10, 10, 60]

        response = await self.get_assessment("2026-12-01", "2026-12-03")

        self.assertEqual(response.status_code, 200)
        assessment = response.json()
        self.assertEqual(assessment["location"]["id"], 3455923)
        self.assertEqual(assessment["coverage"], "full")
        self.assertEqual(assessment["missing_periods"], [])
        self.assertEqual(assessment["best_days"], ["2026-12-01", "2026-12-02"])
        self.assertEqual([day["date"] for day in assessment["daily"]], self.daily_dates)
        self.assertNotIn("current", self.requests[-1].url.params)
        self.assertEqual(self.requests[-1].url.params["forecast_days"], "16")

    async def test_assessment_reports_missing_periods_at_edges_and_between_days(self):
        self.daily_dates = ["2026-12-01", "2026-12-03", "2026-12-20"]
        self.rain_probabilities = [70, 30, 0]

        response = await self.get_assessment("2026-11-30", "2026-12-05")

        self.assertEqual(response.status_code, 200)
        assessment = response.json()
        self.assertEqual(assessment["coverage"], "partial")
        self.assertEqual(assessment["best_days"], ["2026-12-03"])
        self.assertEqual(
            assessment["missing_periods"],
            [
                {"start_date": "2026-11-30", "end_date": "2026-11-30"},
                {"start_date": "2026-12-02", "end_date": "2026-12-02"},
                {"start_date": "2026-12-04", "end_date": "2026-12-05"},
            ],
        )

    async def test_assessment_without_coverage_lists_the_entire_period(self):
        response = await self.get_assessment("2027-03-01", "2027-03-15")

        self.assertEqual(response.status_code, 200)
        assessment = response.json()
        self.assertEqual(assessment["coverage"], "none")
        self.assertEqual(assessment["daily"], [])
        self.assertEqual(assessment["best_days"], [])
        self.assertEqual(
            assessment["missing_periods"],
            [{"start_date": "2027-03-01", "end_date": "2027-03-15"}],
        )

    async def test_invalid_dates_and_ids_are_rejected_before_lookup(self):
        for start, end, location_id in [
            ("2026-12-02", "2026-12-01", 3455923),
            ("2026-02-30", "2026-12-01", 3455923),
            ("2026-12-01", "2026-12-01", 2147483648),
        ]:
            with self.subTest(start=start, end=end, location_id=location_id):
                self.assertEqual(
                    (await self.get_assessment(start, end, location_id=location_id)).status_code,
                    422,
                )

        self.assertEqual((await self.client.get("/api/v1/weather/0")).status_code, 422)
        self.assertEqual(self.requests, [])

    async def test_unknown_location_returns_404_without_forecast_request(self):
        responses = [
            await self.client.get("/api/v1/weather/1"),
            await self.get_assessment("2026-12-01", "2026-12-01", location_id=1),
        ]

        for response in responses:
            self.assertEqual(response.status_code, 404)
            self.assertEqual(response.json()["error"], "location_not_found")
        self.assertEqual([request.url.path for request in self.requests], ["/v1/get", "/v1/get"])

    async def test_forecast_provider_failure_returns_503(self):
        self.forecast_status = 502
        response = await self.get_assessment("2026-12-01", "2026-12-01")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["error"], "external_api_unavailable")

    async def test_assessment_reports_invalid_forecast_data_as_provider_error(self):
        self.rain_probabilities = []
        response = await self.get_assessment("2026-12-01", "2026-12-01")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["error"], "external_api_unavailable")
