@echo off
echo ========================================
echo   Установка автозапуска VietBot
echo ========================================
echo.
echo Задача будет запускать VietBot каждый день в 18:00
echo.

schtasks /Create /TN "VietBot_Daily" /XML "%~dp0VietBot_Daily.xml" /F

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo   ✓ Успешно установлено!
    echo ========================================
    echo.
    echo Бот будет запускаться автоматически каждый день в 18:00
    echo.
    echo Для проверки откройте "Планировщик заданий Windows"
    echo и найдите задачу "VietBot_Daily"
    echo.
    echo Команды:
    echo - Удалить задачу: schtasks /Delete /TN "VietBot_Daily" /F
    echo - Запустить вручную: schtasks /Run /TN "VietBot_Daily"
    echo - Отключить: schtasks /Change /TN "VietBot_Daily" /DISABLE
    echo.
) else (
    echo.
    echo ========================================
    echo   ✗ Ошибка установки
    echo ========================================
    echo.
    echo Запустите этот файл от имени администратора:
    echo Правой кнопкой -> Запуск от имени администратора
    echo.
)

pause
