import os
import requests
import pandas as pd

CITY = "Raipur"
LAT = 21.25
LON = 81.63


def fetch_weather(lat, lon, city, past_days=7):
    """Fetch hourly weather for one city from Open-Meteo."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,apparent_temperature,visibility",
        "past_days": past_days,
        "timezone": "Asia/Kolkata",
    }
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()          # stops with an error if the request failed
    data = response.json()

    df = pd.DataFrame(data["hourly"])    # turn the lists into a table
    df["city"] = city
    return df


if __name__ == "__main__":
    df = fetch_weather(LAT, LON, CITY)
    print(df.head())
    print("\nShape (rows, columns):", df.shape)

    os.makedirs("data/raw", exist_ok=True)
    filename = f"data/raw/weather_{CITY.lower()}.csv"
    df.to_csv(filename, index=False)
    print("Saved to", filename)