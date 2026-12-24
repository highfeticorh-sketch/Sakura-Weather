@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
    python sakura_weather.py
) else (
    py sakura_weather.py
)
if errorlevel 1 pause
