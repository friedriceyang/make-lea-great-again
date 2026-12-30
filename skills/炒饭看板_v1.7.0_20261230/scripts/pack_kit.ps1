# 炒饭看板 · 中台分包（供内网/私发，产物不入公开仓库）
#
# 用途: 公开仓库只放代码，ops.db 与含电话的台账不能进公开仓库。
#       需要给另一台机器 / 另一个智能体部署时，用本脚本打一个「可部署中台包」，
#       通过内网、U 盘或私有仓库传过去，再用 deploy.ps1 一键装。
#
# 用法:
#   powershell -ExecutionPolicy Bypass -File pack_kit.ps1
#   powershell -ExecutionPolicy Bypass -File pack_kit.ps1 -Out "D:\out\中台包_20261214.zip"
#   powershell -ExecutionPolicy Bypass -File pack_kit.ps1 -IncludeReports    # 连 reports 一起带
#
# 默认打包内容:
#   data\ops.db、data\*.json 台账、lib\、scripts\、nightcity\src\、nightcity\data\
#   nightcity\dist\index.html、index.html、serve.py、启动脚本、.gitignore
# 默认排除:
#   backup\、*.gz、nightcity\verify\、*.bak_*、data\raw\
#   reports\ 仅含 md/html/docx，不含视频与截图（-IncludeReports 才带）

param(
    [string]$Out = "",
    [switch]$IncludeReports,
    [string]$Root = ""
)

$ErrorActionPreference = "Continue"
$scriptDir = $PSScriptRoot
$cfg = Join-Path (Split-Path $scriptDir -Parent) ".mlga_root"

function Resolve-MlgaRoot {
    param([string]$Given)
    if ($Given) { return $Given }
    if ($env:MLGA_ROOT) { return $env:MLGA_ROOT }
    if (Test-Path $cfg) {
        $line = (Get-Content $cfg -Encoding UTF8 -TotalCount 1)
        if ($line) {
            $line = $line.Trim().TrimStart([char]0xFEFF)
            if ($line) { return $line }
        }
    }
    return "D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
}

function Test-HasDb($p) { return [System.IO.File]::Exists((Join-Path $p "data\ops.db")) }

$Root = Resolve-MlgaRoot $Root
if (-not (Test-HasDb $Root)) {
    Write-Output "FAIL: 中台根缺少 data\ops.db，无法分包: $Root"
    exit 1
}
if (-not $Out) {
    $Out = Join-Path "D:\MLGA" ("中台部署包_{0}.zip" -f (Get-Date -Format "yyyyMMdd_HHmm"))
}

$stage = Join-Path $env:TEMP ("mlga_kit_" + [Guid]::NewGuid().ToString("N").Substring(0, 8))
$stageRoot = Join-Path $stage "中台"
New-Item -ItemType Directory -Path $stageRoot -Force | Out-Null

$roboArgs = @($Root, $stageRoot, "/E",
    "/XD", "backup", "verify", "raw", "_build", "_baseline_backup",
    "/XF", "*.gz", "*.bak_*",
    "/NFL", "/NDL", "/NJH", "/NJS", "/NP")
if (-not $IncludeReports) {
    $roboArgs += "/XD"
    $roboArgs += "reports"
} else {
    $roboArgs += "/XF"
    $roboArgs += "*.mp4"
    $roboArgs += "*.png"
    $roboArgs += "*.jpg"
}
$null = robocopy @roboArgs

# 顺带把 skill 本体（父目录）放进去，形成「数据 + 部署工具」一体包
# 注意: $PSScriptRoot 是 <skill>\scripts，skill 根在它的上一级
$skillRoot = Split-Path $scriptDir -Parent
Copy-Item -LiteralPath $skillRoot -Destination (Join-Path $stage "炒饭看板") -Recurse -Force
$kitSkill = Join-Path $stage "炒饭看板"
if (Test-Path $kitSkill) {
    Remove-Item (Join-Path $kitSkill ".mlga_root") -Force -ErrorAction SilentlyContinue
    Remove-Item (Join-Path $kitSkill "scripts\__pycache__") -Recurse -Force -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Path (Join-Path $stageRoot "deploy") -Force | Out-Null
    Copy-Item (Join-Path $kitSkill "scripts\deploy.ps1") -Destination (Join-Path $stageRoot "deploy") -Force
}

# 包内说明（纯文本，避免新机器打不开）
$readme = @"
MLGA 中台部署包
===============
生成时间: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
来源中台: $Root

包内结构
  中台\            中台本体（含 data\ops.db、scripts、nightcity、serve.py）
  炒饭看板\        部署与运维 skill（doctor / dashboard_refresh / autostart / deploy）
  中台\deploy\      deploy.ps1 副本

三步部署（在新机器上）
  1) 把「中台」整个目录放到目标位置
  2) python 炒饭看板\scripts\doctor.py --root "<目标路径>"
  3) powershell -ExecutionPolicy Bypass -File 炒饭看板\scripts\autostart.ps1 -Action install -Root "<目标路径>"

或一步到位（推荐，自动完成 2 与 3）
  powershell -ExecutionPolicy Bypass -File 炒饭看板\scripts\deploy.ps1 -Source "<本包zip>" -Root "<目标路径>"

注意
  - 本包含 ops.db（客户/订单/金额）与含电话的台账，仅限内网或私有渠道传递，禁止上传公开仓库
  - 端口默认 8899；多套并存时用 -Port 指定不同端口
"@
Set-Content -Path (Join-Path $stage "部署说明.txt") -Value $readme -Encoding UTF8

if ([System.IO.File]::Exists($Out)) { Remove-Item $Out -Force }
Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $Out -CompressionLevel Optimal
Remove-Item $stage -Recurse -Force

$size = (Get-Item $Out).Length
Write-Output ("OK: 已生成部署包 {0}  ({1:N1} MB)" -f $Out, ($size / 1MB))
Write-Output "  含 ops.db: 是 ｜ 含 reports: $([bool]$IncludeReports) ｜ 已排除 backup/verify/*.gz"
Write-Output "  传递渠道: 内网共享、U 盘、私有仓库 —— 不得上传公开仓库"
