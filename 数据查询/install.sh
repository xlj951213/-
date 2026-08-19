#!/usr/bin/env bash
# 数据查询 技能包 - 交互式安装脚本
# 引导用户填写 Berserker Adhoc Token 并生成 adhoc-config.json

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_PATH="$SCRIPT_DIR/adhoc-config.json"
EXAMPLE_PATH="$SCRIPT_DIR/adhoc-config.example.json"

echo "=========================================="
echo "  数据查询 (Berserker Adhoc) 安装向导"
echo "=========================================="
echo ""

# 检查 Python3
if ! command -v python3 >/dev/null 2>&1; then
  echo "❌ 未检测到 python3，请先安装 Python 3"
  exit 1
fi
echo "✅ Python3: $(python3 --version)"
echo ""

# 已存在配置则提示
if [ -f "$CONFIG_PATH" ]; then
  echo "⚠️  已存在 adhoc-config.json"
  read -r -p "是否覆盖？[y/N]: " overwrite
  if [[ ! "$overwrite" =~ ^[Yy]$ ]]; then
    echo "已取消，保留原有配置。"
    exit 0
  fi
fi

echo "🔑 请先在浏览器申请 Adhoc Token："
echo "   https://bxk.bilibili.co/bxk-token"
echo ""
echo "（在该页面登录 SSO 后即可看到自己的 username 和 token）"
echo ""

# 交互填写
read -r -p "请输入你的 username（如 zhangsan）: " USERNAME
while [ -z "$USERNAME" ]; do
  read -r -p "username 不能为空，请重新输入: " USERNAME
done

read -r -p "请输入你的 token（以 adhoc_ 开头）: " TOKEN
while [ -z "$TOKEN" ]; do
  read -r -p "token 不能为空，请重新输入: " TOKEN
done

read -r -p "请输入 baseUrl（回车使用默认 https://berserker.bilibili.co）: " BASEURL
BASEURL=${BASEURL:-https://berserker.bilibili.co}

# 写入配置
cat > "$CONFIG_PATH" <<JSON
{
  "username": "$USERNAME",
  "token": "$TOKEN",
  "baseUrl": "$BASEURL"
}
JSON

chmod 600 "$CONFIG_PATH"

echo ""
echo "✅ 已生成 $CONFIG_PATH"
echo ""
echo "📌 测试一下吧："
echo "   echo \"SELECT 1\" | python3 \"$SCRIPT_DIR/scripts/adhoc.py\" --config \"$CONFIG_PATH\""
echo ""
echo "🎉 安装完成！"
