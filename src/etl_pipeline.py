from src.extraction.weather_api import fetch_weather
from src.extraction.air_quality_api import fetch_air_quality
from src.transformation.cleaning import clean_weather, clean_air_quality
from src.loading.mysql_loader import load_weather, load_air_quality

CITIES = {
    "Raipur": (21.25, 81.63),
    "Bhopal": (23.25, 77.41),
    "Delhi": (28.61, 77.21),
    "Mumbai": (19.07, 72.88),
}


def run():
    for city, (lat, lon) in CITIES.items():
        print(f"--- {city} ---")
        load_weather(clean_weather(fetch_weather(lat, lon, city)))
        load_air_quality(clean_air_quality(fetch_air_quality(lat, lon, city)))


if __name__ == "__main__":
    run()