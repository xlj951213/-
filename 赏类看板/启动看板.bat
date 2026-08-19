@echo off
chcp 65001 >nul
cd /d "%~dp0"

where python >nul 2>&1
if errorlevel 1 (
  echo [错误] 未找到 Python，请先安装 Python3 并勾选 Add to PATH
  pause
  exit /b 1
)

if not exist "adhoc-config.json" (
  if exist "%USERPROFILE%\.cursor\skills\adhoc-data-query\adhoc-config.json" (
    echo 未找到本目录配置，将使用本机 Cursor skill 里的 Adhoc 配置启动...
  ) else (
    echo [错误] 缺少 adhoc-config.json
    echo 请复制 adhoc-config.example.json 为 adhoc-config.json，填入自己的 username 和 token
    echo Token 申请: https://bxk.bilibili.co/bxk-token
    pause
    exit /b 1
  )
)

echo 正在启动赏类看板（仅本机）...
echo 浏览器打开 http://127.0.0.1:8765/
echo 不要直接双击 HTML 文件
python -X utf8 board_server.py
pause
