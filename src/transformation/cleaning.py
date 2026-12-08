import pandas as pd


def clean_weather(df):
    """Clean raw Open-Meteo weather data."""
    df = df.copy()

    #  Clear, consistent column names
    df = df.rename(columns={"time": "timestamp"})

    # Text -> datetime
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    #  Remove duplicates and rows missing key values
    df = df.drop_duplicates(subset=["city", "timestamp"])
    df = df.dropna(subset=["temperature_2m"])

    #  Remove impossible values
    df = df[df["temperature_2m"].between(-60, 60)]
    df = df[df["relative_humidity_2m"].between(0, 100)]
    df = df[(df["precipitation"] >= 0) & (df["wind_speed_10m"] >= 0)]

    #  Mark forecast rows (hours after now)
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