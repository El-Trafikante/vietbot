@echo off
cd /d "%~dp0"
echo ================================================
echo VietBot - Запуск
echo ================================================
echo.

.venv\Scripts\python.exe start.py

echo.
echo Нажмите любую клавишу для выхода...
pause > nul
