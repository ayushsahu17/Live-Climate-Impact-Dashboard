import pandas as pd

from src.transformation.cleaning import clean_weather, clean_air_quality


def make_weather():
    return pd.DataFrame({
        "time": [
            "2026-12-01T00:00",  # good row
            "2026-12-01T01:00",  # good row
            "2026-12-01T01:00",  # duplicate of the row above
            "2026-12-01T02:00",  # impossible temperature
            "2026-12-01T03:00",  # impossible humidity
        ],
        "temperature_2m": [20.0, 21.0, 21.0, 999.0, 22.0],
        "relative_humidity_2m": [60, 65, 65, 70, 150],
        "precipitation": [0.0, 0.0, 0.0, 0.0, 0.0],
        "wind_speed_10m": [3.0, 4.0, 4.0, 5.0, 6.0],
        "city": ["Raipur"] * 5,
    })


def make_air():
    return pd.DataFrame({
        "time": [
            "2026-12-01T00:00",  # good row
            "2026-12-01T01:00",  # every pollutant missing
            "2026-12-01T02:00",  # negative pm10
            "2026-12-01T03:00",  # one pollutant missing (should be kept)
        ],
        "pm10": [90.0, None, -5.0, 80.0],
        "pm2_5": [85.0, None, 70.0, 75.0],
        "nitrogen_dioxide": [30.0, None, 28.0, 29.0],
        "ozone": [50.0, None, 45.0, None],
        "us_aqi": [160, None, 150, 155],
        "city": ["Raipur"] * 4,
    })


def test_weather_renames_and_converts_time():
    df = clean_weather(make_weather())
    assert "timestamp" in df.columns
    assert "time" not in df.columns
    assert pd.api.types.is_datetime64_any_dtype(df["timestamp"])


def test_weather_removes_duplicates_and_bad_values():
    df = clean_weather(make_weather())
    assert len(df) == 2
    assert df["temperature_2m"].between(-60, 60).all()
    assert df["relative_humidity_2m"].between(0, 100).all()
    assert not df.duplicated(["city", "timestamp"]).any()


def test_weather_flags_forecast_rows():
    raw = make_weather().iloc[:2].copy()
    raw["time"] = ["2000-01-01T00:00", "2099-01-01T00:00"]
    df = clean_weather(raw)
    assert df["is_forecast"].tolist() == [False, True]


def test_air_drops_empty_and_negative_rows():
    df = clean_air_quality(make_air())
    assert len(df) == 2                      # good row + partially missing row
    assert (df["pm10"].dropna() >= 0).all()


def test_air_keeps_partially_missing_rows():
    df = clean_air_quality(make_air())
    assert df["ozone"].isna().sum() == 1     # the 03:00 row kept its NaN


def test_air_has_forecast_column():
    df = clean_air_quality(make_air())
    assert "is_forecast" in df.columns