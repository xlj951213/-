#!/usr/bin/env bash
# 赏类看板 · Linux/macOS 启动（仅本机）
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[错误] 未找到 python3"
  exit 1
fi

export BOARD_HOST="${BOARD_HOST:-127.0.0.1}"
export BOARD_PORT="${BOARD_PORT:-8765}"

echo "正在启动赏类看板（仅本机）..."
echo "浏览器打开 http://127.0.0.1:${BOARD_PORT}/"
echo "不要直接打开 HTML 文件"
exec python3 -X utf8 board_server.py
