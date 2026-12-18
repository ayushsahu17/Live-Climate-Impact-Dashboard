CREATE DATABASE IF NOT EXISTS climate_db;
USE climate_db;

CREATE TABLE IF NOT EXISTS weather (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    city VARCHAR(64) NOT NULL,
    timestamp DATETIME NOT NULL,
    temperature_2m DOUBLE NULL,
    apparent_temperature DOUBLE NULL,
    relative_humidity_2m DOUBLE NULL,
    wind_speed_10m DOUBLE NULL,
    visibility_km DOUBLE NULL,
    precipitation DOUBLE NULL,
    is_forecast TINYINT(1) NOT NULL DEFAULT 0,
    UNIQUE KEY uq_weather_city_ts (city, timestamp)
);

CREATE TABLE IF NOT EXISTS air_quality (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    city VARCHAR(64) NOT NULL,
    timestamp DATETIME NOT NULL,
    us_aqi DOUBLE NULL,
    pm2_5 DOUBLE NULL,
    pm10 DOUBLE NULL,
    nitrogen_dioxide DOUBLE NULL,
    ozone DOUBLE NULL,
    UNIQUE KEY uq_aq_city_ts (city, timestamp)
);

CREATE OR REPLACE VIEW climate_combined AS
SELECT
    w.city,
    w.timestamp,
    DATE(w.timestamp) AS day,
    HOUR(w.timestamp) AS hour_of_day,
    w.temperature_2m,
    w.apparent_temperature,
    w.relative_humidity_2m,
    w.wind_speed_10m,
    w.visibility_km,
    w.precipitation,
    w.is_forecast,
    a.us_aqi,
    a.pm2_5,
    a.pm10,
    a.nitrogen_dioxide,
    a.ozone,
    CASE
        WHEN a.us_aqi <= 50 THEN '1 Good'
        WHEN a.us_aqi <= 100 THEN '2 Moderate'
        WHEN a.us_aqi <= 150 THEN '3 Unhealthy for Sensitive'
        WHEN a.us_aqi <= 200 THEN '4 Unhealthy'
        ELSE '5 Very Unhealthy'
    END AS aqi_category
FROM weather w
LEFT JOIN air_quality a
    ON w.city = a.city
   AND w.timestamp = a.timestamp;