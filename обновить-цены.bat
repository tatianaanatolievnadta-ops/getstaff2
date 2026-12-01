@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Обновление цен GETSTUFF с Wildberries ===
echo Запускайте этот файл в обычном Проводнике / cmd, НЕ из Cursor.
echo.
set PYTHONIOENCODING=utf-8
python scripts\sync-prices.py
if errorlevel 1 (
  echo.
  echo Не удалось скачать цены. Нужен интернет из РФ или VPN Россия.
  pause
  exit /b 1
)
echo.
echo Готово. Если нужно выложить на сайт — напишите в чат: "задеплой цены"
pause
