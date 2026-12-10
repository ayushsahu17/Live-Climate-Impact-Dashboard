import requests
import pandas as pd


def fetch_air_quality(lat, lon, city, past_days=7):
    """Fetch hourly air quality for one city from Open-Meteo."""
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "pm10,pm2_5,nitrogen_dioxide,ozone,us_aqi",
        "past_days": past_days,
        "timezone": "Asia/Kolkata",
    }
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    df = pd.DataFrame(response.json()["hourly"])
    df["city"] = city
    return df


if __name__ == "__main__":
    df = fetch_air_quality(21.25, 81.63, "Raipur")
    print(df.head())
    print("\nShape:", df.shape)
    print("\nMissing values:")
    print(df.isna().sum())
    print(df.describe())