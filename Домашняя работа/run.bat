@echo off
setlocal
set "PYTHONPATH=%~dp0;%PYTHONPATH%"
if exist "%~dp0.venv\Scripts\python.exe" (
    "%~dp0.venv\Scripts\python.exe" -P -m src %*
    exit /b
)
where py >nul 2>nul
if errorlevel 1 (
    python -P -m src %*
) else (
    py -3 -P -m src %*
)
exit /b %errorlevel%
