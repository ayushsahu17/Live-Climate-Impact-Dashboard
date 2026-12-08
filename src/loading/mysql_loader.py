from sqlalchemy import text
from src.database import get_engine


def load_weather(df):
    """Insert rows into the weather table; update them if they already exist."""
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