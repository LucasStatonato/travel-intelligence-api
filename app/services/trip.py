from datetime import date

from app.schemas.trip import TripAssessmentResponse, TripPeriod
from app.schemas.weather import MAX_FORECAST_DAYS
from app.services.location import LocationService
from app.services.weather import WeatherService


class TripService:
    def __init__(self) -> None:
        self.location_service = LocationService()
        self.weather_service = WeatherService(location_service=self.location_service)

    async def assess(
        self, location_id: int, start_date: date, end_date: date
    ) -> TripAssessmentResponse:
        location = await self.location_service.get_by_id(location_id)
        forecast = await self.weather_service.get_daily_forecast(location, MAX_FORECAST_DAYS)
        daily = sorted(
            (day for day in forecast if start_date <= day.date <= end_date),
            key=lambda day: day.date,
        )

        missing_periods = []
        next_day = start_date.toordinal()
        for day in daily:
            day_number = day.date.toordinal()
            if next_day < day_number:
                missing_periods.append(
                    TripPeriod(
                        start_date=date.fromordinal(next_day),
                        end_date=date.fromordinal(day_number - 1),
                    )
                )
            next_day = day_number + 1
        if next_day <= end_date.toordinal():
            missing_periods.append(
                TripPeriod(start_date=date.fromordinal(next_day), end_date=end_date)
            )

        lowest_probability = min((day.precipitation_probability for day in daily), default=None)
        best_days = [day.date for day in daily if day.precipitation_probability == lowest_probability]
        coverage = "full"
        if not daily:
            coverage = "none"
        elif missing_periods:
            coverage = "partial"

        return TripAssessmentResponse(
            location=location,
            start_date=start_date,
            end_date=end_date,
            coverage=coverage,
            daily=daily,
            missing_periods=missing_periods,
            best_days=best_days,
        )
