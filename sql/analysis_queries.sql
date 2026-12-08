USE climate_db;

-- 1. Daily average, min and max temperature (measured data only)
SELECT DATE(timestamp) AS day,
       ROUND(AVG(temperature_2m), 1) AS avg_temp,
       MIN(temperature_2m) AS min_temp,
       MAX(temperature_2m) AS max_temp
FROM weather
WHERE is_forecast = 0
GROUP BY DATE(timestamp)
ORDER BY day;

-- 2. Hottest 5 hours recorded
SELECT timestamp, temperature_2m
FROM weather
WHERE is_forecast = 0
ORDER BY temperature_2m DESC
LIMIT 5;

-- 3. Average temperature by hour of day (shows the day/night cycle)
SELECT HOUR(timestamp) AS hour_of_day,
       ROUND(AVG(temperature_2m), 1) AS avg_temp
FROM weather
WHERE is_forecast = 0
GROUP BY HOUR(timestamp)
ORDER BY hour_of_day;

-- 4. Rolling 24-hour average temperature
SELECT timestamp,
       temperature_2m,
       ROUND(AVG(temperature_2m) OVER (
           ORDER BY timestamp
           ROWS BETWEEN 23 PRECEDING AND CURRENT ROW
       ), 2) AS rolling_24h_avg
FROM weather
ORDER BY timestamp;