# Live Climate Impact Dashboard

An end-to-end data project that pulls hourly **weather** and **air quality** data for four Indian cities (Raipur, Bhopal, Delhi, Mumbai), cleans it with Python, stores it in **MySQL**, and presents it in two dashboards: an interactive **Streamlit** app and a two-page dark glass-style **Power BI** report.

## Screenshots

**Power BI, page 1: current conditions for the selected city**

![Power BI page 1](docs/powerbi_dashboard_page1.png)

**Power BI, page 2: weather vs pollution across all four cities**

![Power BI page 2](docs/powerbi_dashboard_page2.png)

**Streamlit dashboard**

![Streamlit dashboard](docs/Streamlite_dashboard1.png)

![Streamlit dashboard](docs/Streamlite_dashboard2.png)

![Streamlit dashboard](docs/Streamlite_dashboard3.png)


## What it answers

- Which city has the worst air quality, and when does it get worst?
- How do wind, visibility and temperature relate to pollution?
- How much of the data is measured, and how much is forecast?

## Architecture

```
Open-Meteo APIs  ->  Extract  ->  Clean  ->  MySQL  ->  Streamlit dashboard
 (weather + air)     (requests)   (pandas)   (upsert)   Power BI (CSV export)
                                                ^
                          Windows Task Scheduler runs the pipeline hourly
```

1. **Extract:** hourly weather and air quality for the last 7 days plus the forecast, for each city.
2. **Clean:** rename columns, convert types, remove duplicates and impossible values, flag forecast rows.
3. **Load:** upsert into MySQL, so re-running the pipeline never creates duplicates.
4. **Combine:** a SQL view (`climate_combined`) joins weather and air quality by city and hour and adds an AQI category.
5. **Present:** Streamlit reads MySQL directly. Power BI reads a CSV exported from the same view.

## Tech stack

| Area | Tools |
|---|---|
| Language | Python 3.12 |
| Data | pandas, requests |
| Database | MySQL 8, SQLAlchemy, PyMySQL |
| Dashboards | Streamlit, Plotly, Power BI (DAX) |
| Testing | pytest |
| Automation | Windows Task Scheduler, batch file |

## Project structure

```
Live-Climate-Impact-Dashboard/
├── app/
│   ├── streamlit_app.py        # entry point
│   ├── dashboard.py            # filters, KPI cards, charts
│   └── ai_analyst.py           # placeholder, not built yet
├── data/
│   ├── raw/                    # untouched API responses (not in Git)
│   └── processed/              # cleaned files (not in Git)
├── docs/                       # screenshots used in this README
├── notebooks/
│   └── climate_eda.ipynb       # exploratory analysis
├── powerbi/
│   ├── climate_dashboard.pbix  # two-page Power BI report
│   ├── dashboard_background.png        # page 1 background
│   ├── dashboard_background_page2.png  # page 2 background
│   └── icons/                  # sunrise and sunset icons
├── sql/
│   ├── schema.sql              # tables and view
│   └── analysis_queries.sql    # daily stats, hottest hours, rolling average
├── src/
│   ├── extraction/             # weather_api.py, air_quality_api.py
│   ├── transformation/         # cleaning.py
│   ├── loading/                # mysql_loader.py
│   ├── database.py             # SQLAlchemy engine
│   ├── etl_pipeline.py         # extract -> clean -> load for all cities
│   └── export_powerbi.py       # writes powerbi/climate_combined.csv
├── tests/
│   └── test_data.py            # unit tests for the cleaning rules
├── run_pipeline.bat            # what Task Scheduler runs
├── requirements.txt
└── .env.example
```

## Data

| Source | Endpoint | Fields |
|---|---|---|
| Open-Meteo forecast API | `api.open-meteo.com/v1/forecast` | temperature, feels-like temperature, humidity, precipitation, wind speed, visibility |
| Open-Meteo air quality API | `air-quality-api.open-meteo.com/v1/air-quality` | PM10, PM2.5, NO2, ozone, US AQI |

No API key is needed. Timestamps use the `Asia/Kolkata` time zone.

### Cleaning rules (`src/transformation/cleaning.py`)

- `time` is renamed to `timestamp` and converted from text to a datetime.
- Duplicates on `city` + `timestamp` are removed.
- Rows with no temperature (weather) or no pollutant values at all (air quality) are dropped.
- Impossible values are removed: temperature outside -60 to 60 C, humidity outside 0 to 100 %, and negative wind, rain or pollutant readings.
- Visibility is converted from metres to kilometres.
- Every row gets an `is_forecast` flag (`True` for hours after the current time), so predictions are never presented as measurements.

## Setup

### 1. Clone and install

```bash
git clone https://github.com/ayushsahu17/Live-Climate-Impact-Dashboard.git
cd Live-Climate-Impact-Dashboard
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

### 2. Create the database

Run `sql/schema.sql` in MySQL (Workbench or the command line). It creates the `climate_db` database, the `weather` and `air_quality` tables, and the `climate_combined` view. The unique key on `(city, timestamp)` is what makes the pipeline safe to re-run.

### 3. Configure credentials

Copy `.env.example` to `.env` and fill in your values:

```
DB_HOST=localhost
DB_USER=your_user
DB_PASSWORD=your_password
DB_NAME=climate_db
```

`.env` is listed in `.gitignore` and is never committed.

## Run it

```bash
python -m src.etl_pipeline          # fetch, clean and load all four cities
python -m src.export_powerbi        # write powerbi/climate_combined.csv
streamlit run app/streamlit_app.py  # open http://localhost:8501
python -m pytest -v                 # run the tests
```

### Keep it updated (Windows)

`run_pipeline.bat` runs the pipeline and the CSV export and writes a timestamped log to `pipeline.log`. Schedule it with Task Scheduler:

1. Create a task that starts `run_pipeline.bat`.
2. Trigger: daily, repeating every 1 hour.
3. Conditions: do not require AC power. Settings: run as soon as possible after a missed start.

The API returns only the last 7 days, so if the computer is off for longer than that, the hours in between cannot be recovered.

## Dashboards

### Streamlit

- City multi-select and an "include forecast hours" switch
- KPI cards: average temperature, average AQI, peak PM2.5
- Temperature and AQI over time, average AQI by city, temperature vs AQI scatter
- Data is cached for five minutes

### Power BI

Open `powerbi/climate_dashboard.pbix` in Power BI Desktop. It reads `powerbi/climate_combined.csv`, which `python -m src.export_powerbi` writes after every pipeline run. Click **Home > Refresh** to load the latest data. The page backgrounds are images, and the cards, charts and DAX measures sit on top of them.

**Page 1, current conditions.** A city dropdown (single select) drives every visual:

- Hero card with the latest temperature, feels-like value and AQI
- Seven-day temperature strip and an hourly temperature trend
- Stat cards: humidity, wind speed, visibility, precipitation, average AQI, peak PM2.5
- AQI gauge with PM10, PM2.5, NO2 and ozone

**Page 2, weather vs pollution.** All four cities side by side:

- Share of hours above AQI 150, the most polluted hour of the day, and average AQI in calm vs windy hours
- AQI over time by city and AQI by hour of day
- Wind speed vs PM2.5 and visibility vs PM2.5 (daily averages per city)
- Share of hours in each AQI category, per city

The model contains about 40 DAX measures, organised into display folders (for example Air Quality and Day Strip).

## Findings

Average US AQI over measured hours, 3 to 10 December 2026:

| City | Average AQI | Band |
|---|---|---|
| Delhi | 194 | Unhealthy |
| Raipur | 166 | Unhealthy |
| Mumbai | 155 | Unhealthy |
| Bhopal | 127 | Unhealthy for sensitive groups |

From the Power BI report, measured hours from 3 to 17 December 2026:

- About 54% of measured hours were above AQI 150.
- Visibility falls as PM2.5 rises, clearest in Delhi's days.
- Wind has only a weak effect in this sample: average AQI was 155 in calm hours (under 3 km/h) against 147 in windy hours (6 km/h or more).
- Only Mumbai shows a clear evening peak (around 18:00 to 19:00). The other cities are nearly flat across the day.
- PM2.5 peaked at about 249 ug/m3 in the Streamlit view, many times the WHO 24-hour guideline of 15 ug/m3.

These results come from about two weeks of data and describe patterns, not causes. They change as the data window moves, so re-run `sql/analysis_queries.sql` for current values.

## Data notes and limitations

- **Air quality values are model estimates** (CAMS, through Open-Meteo), not readings from ground sensors.
- **Forecast hours are stored but flagged** with `is_forecast`. Both dashboards show measured hours by default.
- **Some Power BI values are derived, not observed.** Sunrise and sunset, the weather condition and icons, and the rain-chance bars are calculated in DAX. They are not observations from the API.
- **Limited history.** The database holds only what the pipeline has collected so far, which grows over time.
- **Precipitation is near zero in December**, so rain-related visuals stay mostly empty until the monsoon.
- **Power BI Desktop does not refresh itself.** Press Refresh after the pipeline runs.
- **The scheduler only runs while the computer is on** and you are signed in.

## Testing

`tests/test_data.py` has six unit tests for the cleaning functions. They use small fake tables, so they need neither MySQL nor internet access. They cover renaming and datetime conversion, duplicate and impossible-value removal, forecast flagging, empty and negative air quality rows, and keeping rows that have only one missing pollutant.

## Future improvements

- Add pressure, UV index, sunrise and sunset, SO2 and CO to the pipeline, and replace the derived Power BI values with real data
- Add more cities and build a longer history
- Deploy the Streamlit app with a hosted MySQL database
- Add the AI analyst tab for plain-English questions about the data
- Move the Power BI report to the Power BI service for scheduled refresh

## Data source

Weather and air quality data come from [Open-Meteo](https://open-meteo.com/). Air quality values come from the CAMS atmospheric model. Check Open-Meteo's terms for usage and attribution requirements.
