from src.extraction.weather_api import fetch_weather
from src.transformation.cleaning import clean_weather
from src.loading.mysql_loader import load_weather

CITIES = {"Raipur": (21.25, 81.63)}


def run():
    for city, (lat, lon) in CITIES.items():
        raw = fetch_weather(lat, lon, city)
        clean = clean_weather(raw)
        load_weather(clean)


if __name__ == "__main__":
    run()