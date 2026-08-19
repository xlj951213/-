# 出清→在线父品 技能 · Windows 安装
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

Write-Host "=========================================="
Write-Host "  clearance-online-parent 安装向导"
Write-Host "=========================================="
Write-Host ""

$py = $null
foreach ($c in @("python", "python3")) {
  try {
    $v = & $c -c "import sys; print(sys.version)" 2>$null
    if ($LASTEXITCODE -eq 0) { $py = $c; Write-Host "OK Python: $v"; break }
  } catch {}
}
if (-not $py) {
  Write-Host "未检测到 Python，请先安装 Python 3 并加入 PATH"
  exit 1
}

$cfg = Join-Path $Root "adhoc-config.json"
if (Test-Path $cfg) {
  $ans = Read-Host "已存在 adhoc-config.json，是否覆盖？[y/N]"
  if ($ans -notmatch '^[Yy]$') {
    Write-Host "已取消，保留原配置。"
    exit 0
  }
}

# 若同级已有 adhoc-data-query 配置，可复用
$sibling = Join-Path (Split-Path $Root -Parent) "adhoc-data-query\adhoc-config.json"
if ((Test-Path $sibling) -and -not (Test-Path $cfg)) {
  $reuse = Read-Host "检测到 adhoc-data-query 配置，是否直接复制？[Y/n]"
  if ($reuse -notmatch '^[Nn]$') {
    Copy-Item $sibling $cfg
    Write-Host "已复制: $cfg"
    Write-Host "安装完成。可运行:"
    Write-Host "  $py scripts\query_online_parents.py --config adhoc-config.json --date 20260727 --sql-only"
    exit 0
  }
}

Write-Host ""
Write-Host "请先申请 Token: https://bxk.bilibili.co/bxk-token"
Write-Host ""

$username = Read-Host "username"
while ([string]::IsNullOrWhiteSpace($username)) { $username = Read-Host "username 不能为空，请重新输入" }
$token = Read-Host "token（adhoc_ 开头）"
while ([string]::IsNullOrWhiteSpace($token)) { $token = Read-Host "token 不能为空，请重新输入" }
$base = Read-Host "baseUrl（回车默认 https://berserker.bilibili.co）"
if ([string]::IsNullOrWhiteSpace($base)) { $base = "https://berserker.bilibili.co" }

@{
  username = $username
  token    = $token
  baseUrl  = $base
} | ConvertTo-Json | Set-Content -Path $cfg -Encoding UTF8

Write-Host ""
Write-Host "已生成 $cfg"
Write-Host "尝试安装 openpyxl…"
& $py -m pip install openpyxl -q
Write-Host ""
Write-Host "安装完成。验证："
Write-Host "  $py scripts\query_online_parents.py --config adhoc-config.json --date 20260727 --sql-only"
Write-Host "重启 Cursor 后，对话中说明「查出清在线父品」即可。"
