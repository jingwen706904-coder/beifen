@echo off
chcp 65001 >nul
python -B -X utf8 "%~dp0workflow.py"
if errorlevel 1 (
    pause
    exit /b 1
)
start "" "%~dp0工作台.md"
