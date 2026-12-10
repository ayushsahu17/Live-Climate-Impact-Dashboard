from sqlalchemy import text
from src.database import get_engine


def load_weather(df):
    """Insert weather rows; update them if they already exist."""
    sql = text("""
        INSERT INTO weather
            (city, timestamp, temperature_2m, relative_humidity_2m,
             precipitation, wind_speed_10m, is_forecast)
        VALUES
            (:city, :timestamp, :temperature_2m, :relative_humidity_2m,
             :precipitation, :wind_speed_10m, :is_forecast)
        ON DUPLICATE KEY UPDATE
            temperature_2m = VALUES(temperature_2m),
            relative_humidity_2m = VALUES(relative_humidity_2m),
            precipitation = VALUES(precipitation),
            wind_speed_10m = VALUES(wind_speed_10m),
            is_forecast = VALUES(is_forecast)
    """)
    rows = df.to_dict(orient="records")
    with get_engine().begin() as conn:
        conn.execute(sql, rows)
    print(f"Loaded {len(rows)} rows into weather")


def load_air_quality(df):
    """Insert air quality rows; update them if they already exist."""
    sql = text("""
        INSERT INTO air_quality
            (city, timestamp, pm10, pm2_5, nitrogen_dioxide, ozone, us_aqi, is_forecast)
        VALUES
            (:city, :timestamp, :pm10, :pm2_5, :nitrogen_dioxide, :ozone, :us_aqi, :is_forecast)
        ON DUPLICATE KEY UPDATE
            pm10 = VALUES(pm10),
            pm2_5 = VALUES(pm2_5),
            nitrogen_dioxide = VALUES(nitrogen_dioxide),
            ozone = VALUES(ozone),
            us_aqi = VALUES(us_aqi),
            is_forecast = VALUES(is_forecast)
    """)
    # Turn missing values (NaN) into None so MySQL stores them as NULL
    clean = df.astype(object).where(df.notna(), None)
    rows = clean.to_dict(orient="records")
    with get_engine().begin() as conn:
        conn.execute(sql, rows)
    print(f"Loaded {len(rows)} rows into air_quality")