@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe publish_last.py
pause
