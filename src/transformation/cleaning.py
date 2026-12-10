import pandas as pd


def clean_weather(df):
    """Clean raw Open-Meteo weather data."""
    df = df.copy()
    df = df.rename(columns={"time": "timestamp"})
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.drop_duplicates(subset=["city", "timestamp"])
    df = df.dropna(subset=["temperature_2m"])
    df = df[df["temperature_2m"].between(-60, 60)]
    df = df[df["relative_humidity_2m"].between(0, 100)]
    df = df[(df["precipitation"] >= 0) & (df["wind_speed_10m"] >= 0)]
    df["is_forecast"] = df["timestamp"] > pd.Timestamp.now()
    return df.reset_index(drop=True)


def clean_air_quality(df):
    """Clean raw Open-Meteo air quality data."""
    df = df.copy()
    df = df.rename(columns={"time": "timestamp"})
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.drop_duplicates(subset=["city", "timestamp"])

    cols = ["pm10", "pm2_5", "nitrogen_dioxide", "ozone", "us_aqi"]
    df = df.dropna(subset=cols, how="all")           # drop rows with no pollutant data
    for col in cols:                                  # drop impossible negative values
        df = df[df[col].isna() | (df[col] >= 0)]

    df["is_forecast"] = df["timestamp"] > pd.Timestamp.now()
    return df.reset_index(drop=True)


if __name__ == "__main__":
    raw = pd.read_csv("data/raw/weather_raipur.csv")
    clean = clean_weather(raw)
    print(clean.head())
    print("\nRows before:", len(raw), "| after:", len(clean))
    print("Forecast rows:", clean["is_forecast"].sum())

    clean.to_csv("data/processed/weather_raipur_clean.csv", index=False)
    print("Saved to data/processed/weather_raipur_clean.csv")