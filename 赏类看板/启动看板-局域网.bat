@echo off
chcp 65001 >nul
cd /d "%~dp0"

where python >nul 2>&1
if errorlevel 1 (
  echo [错误] 未找到 Python
  pause
  exit /b 1
)

if not exist "adhoc-config.json" (
  if not exist "%USERPROFILE%\.cursor\skills\adhoc-data-query\adhoc-config.json" (
    echo [错误] 缺少 adhoc-config.json，局域网分享前请先配置 Token
    pause
    exit /b 1
  )
)

echo 正在启动赏类看板（局域网可访问）...
echo 同事请访问: http://你的内网IP:8765/
echo 取数使用【本机】Adhoc Token，请勿对公网开放
set BOARD_HOST=0.0.0.0
set BOARD_PORT=8765
python -X utf8 board_server.py
pause
