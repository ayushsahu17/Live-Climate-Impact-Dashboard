@echo off
cd /d C:\Users\email\Live-Climate-Impact-Dashboard
call venv\Scripts\activate.bat
python -m src.etl_pipeline >> pipeline.log 2>&1