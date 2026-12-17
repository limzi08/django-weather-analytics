from datetime import timedelta
import requests
from django.utils import timezone
from .models import City, WeatherRecord

DEFAULT_CITIES = [
    {"name": "Jakarta", "latitude": -6.2088, "longitude": 106.8456},
    {"name": "Bandung", "latitude": -6.9175, "longitude": 107.6191},
    {"name": "Surabaya", "latitude": -7.2575, "longitude": 112.7521},
    {"name": "Yogyakarta", "latitude": -7.7956, "longitude": 110.3695},
    {"name": "Purwokerto", "latitude": -7.4244, "longitude": 109.2302},
]


def fetch_and_store(days: int = 90) -> int:
    end_date = timezone.localdate()
    start_date = end_date - timedelta(days=days - 1)
    saved_count = 0

    for item in DEFAULT_CITIES:
        city, _ = City.objects.get_or_create(
            name=item["name"],
            defaults={
                "latitude": item["latitude"],
                "longitude": item["longitude"],
            },
        )
        if city.latitude != item["latitude"] or city.longitude != item["longitude"]:
            city.latitude = item["latitude"]
            city.longitude = item["longitude"]
            city.save(update_fields=["latitude", "longitude"])

        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": city.latitude,
            "longitude": city.longitude,
            "daily": "temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum",
            "timezone": "Asia/Jakarta",
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
        }
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        payload = response.json()

        daily = payload.get("daily", {})
        dates = daily.get("time", [])
        temp_means = daily.get("temperature_2m_mean", [])
        temp_maxs = daily.get("temperature_2m_max", [])
        temp_mins = daily.get("temperature_2m_min", [])
        precips = daily.get("precipitation_sum", [])

        for idx, date_str in enumerate(dates):
            WeatherRecord.objects.update_or_create(
                city=city,
                date=date_str,
                defaults={
                    "temp_mean": temp_means[idx] if idx < len(temp_means) else None,
                    "temp_max": temp_maxs[idx] if idx < len(temp_maxs) else None,
                    "temp_min": temp_mins[idx] if idx < len(temp_mins) else None,
                    "precipitation": precips[idx] if idx < len(precips) else None,
                },
            )
            saved_count += 1

    return saved_count
