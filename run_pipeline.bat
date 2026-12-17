@echo off
cd /d C:\Users\email\Live-Climate-Impact-Dashboard
call venv\Scripts\activate.bat
echo === Run started %date% %time% === >> pipeline.log
python -m src.etl_pipeline >> pipeline.log 2>&1
python -m src.export_powerbi >> pipeline.log 2>&1
echo === Run finished %date% %time% === >> pipeline.log