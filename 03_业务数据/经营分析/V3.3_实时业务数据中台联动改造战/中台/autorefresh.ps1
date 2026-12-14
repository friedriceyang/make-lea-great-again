# 中台看板兜底自动刷新（计划任务调用，每 10 分钟一次）
# 逻辑：库比快照新就重建，不新就什么都不做；日志写 backup\autorefresh.log
param([string]$Root = "")

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $Root) { $Root = $env:MLGA_ROOT; if (-not $Root) { $Root = $here } }

$py = $null
foreach ($c in @("C:\Program Files\Python312\python.exe", "C:\Program Files\Python311\python.exe")) {
    if (Test-Path $c) { $py = $c; break }
}
if (-not $py) {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd) { $py = $cmd.Source }
}
if (-not $py) { exit 1 }

$logDir = Join-Path $Root "backup"
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }
$log = Join-Path $logDir "autorefresh.log"

$out = & $py (Join-Path $Root "scripts\auto_refresh.py") --python $py --quiet 2>&1
$code = $LASTEXITCODE
$stamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
"[$stamp] rc=$code $($out -join ' | ')" | Add-Content -Path $log -Encoding UTF8
exit $code