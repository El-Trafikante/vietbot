@echo off
echo ========================================
echo   Удаление автозапуска VietBot
echo ========================================
echo.

schtasks /Delete /TN "VietBot_Daily" /F

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✓ Автозапуск успешно удален
    echo.
) else (
    echo.
    echo ⚠️  Задача не найдена или уже удалена
    echo.
)

pause
