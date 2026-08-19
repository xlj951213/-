#!/usr/bin/env bash
# 赏类看板 · Linux/macOS 局域网启动（取数走本机 Token）
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[错误] 未找到 python3"
  exit 1
fi

export BOARD_HOST="${BOARD_HOST:-0.0.0.0}"
export BOARD_PORT="${BOARD_PORT:-8765}"

echo "正在启动赏类看板（局域网）..."
echo "本机: http://127.0.0.1:${BOARD_PORT}/"
echo "同事访问: http://<你的内网IP>:${BOARD_PORT}/"
echo "取数走你的 Token，仅限可信内网；用完 Ctrl+C"
exec python3 -X utf8 board_server.py
