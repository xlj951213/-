#!/usr/bin/env bash
# clearance-online-parent 安装向导
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

echo "=========================================="
echo "  clearance-online-parent 安装向导"
echo "=========================================="
echo ""

PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1; then
    PY="$c"
    echo "OK Python: $($c --version)"
    break
  fi
done
if [ -z "$PY" ]; then
  echo "未检测到 Python3"
  exit 1
fi

CFG="$ROOT/adhoc-config.json"
if [ -f "$CFG" ]; then
  read -r -p "已存在 adhoc-config.json，是否覆盖？[y/N]: " overwrite
  if [[ ! "$overwrite" =~ ^[Yy]$ ]]; then
    echo "已取消"
    exit 0
  fi
fi

SIBLING="$(dirname "$ROOT")/adhoc-data-query/adhoc-config.json"
if [ -f "$SIBLING" ] && [ ! -f "$CFG" ]; then
  read -r -p "检测到 adhoc-data-query 配置，是否直接复制？[Y/n]: " reuse
  if [[ ! "$reuse" =~ ^[Nn]$ ]]; then
    cp "$SIBLING" "$CFG"
    chmod 600 "$CFG"
    echo "已复制 $CFG"
    exit 0
  fi
fi

echo ""
echo "申请 Token: https://bxk.bilibili.co/bxk-token"
echo ""
read -r -p "username: " USERNAME
while [ -z "$USERNAME" ]; do read -r -p "username 不能为空: " USERNAME; done
read -r -p "token: " TOKEN
while [ -z "$TOKEN" ]; do read -r -p "token 不能为空: " TOKEN; done
read -r -p "baseUrl（回车默认 https://berserker.bilibili.co）: " BASEURL
BASEURL=${BASEURL:-https://berserker.bilibili.co}

cat > "$CFG" <<JSON
{
  "username": "$USERNAME",
  "token": "$TOKEN",
  "baseUrl": "$BASEURL"
}
JSON
chmod 600 "$CFG"

$PY -m pip install openpyxl -q || true
echo ""
echo "已生成 $CFG"
echo "验证: $PY scripts/query_online_parents.py --config adhoc-config.json --date 20260727 --sql-only"
