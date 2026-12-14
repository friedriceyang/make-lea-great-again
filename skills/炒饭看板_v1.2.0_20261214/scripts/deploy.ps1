# 炒饭看板 · 一键部署（把中台 + 服务 + 开机自启一次装好）
#
# 用法（3 种常见姿势）:
#   # ① 中台已在本地，只装环境与自启
#   powershell -ExecutionPolicy Bypass -File deploy.ps1 -Root "<中台根>"
#
#   # ② 从中台包（目录或 zip）拷到指定位置并装好
#   powershell -ExecutionPolicy Bypass -File deploy.ps1 -Source "<中台包.zip|目录>" -Root "<新中台根>"
#
#   # ③ 干跑，只看会做什么
#   powershell -ExecutionPolicy Bypass -File deploy.ps1 -Root "<中台根>" -DryRun
#
# 参数:
#   -Source      中台包来源（目录或 zip）；给了就从它复制到 -Root
#   -Root        目标中台根（缺省按 MLGA_ROOT → .mlga_root → 默认路径解析）
#   -Port        服务端口，默认 8899
#   -NoAutostart 不装开机自启（只装环境与起服务）
#   -NoService   装完不自启服务
#   -Force       目标已存在时先备份再覆盖
#   -DryRun      只打印步骤，不执行
#
# 退出码: 0 成功；1 前置或自检失败；2 参数/路径错误

param(
    [string]$Source = "",
    [string]$Root = "",
    [int]$Port = 8899,
    [switch]$NoAutostart,
    [switch]$NoService,
    [switch]$Force,
    [switch]$DryRun
)

$ErrorActionPreference = "Continue"
$scriptDir = $PSScriptRoot
$doctor = Join-Path $scriptDir "doctor.py"
$autostart = Join-Path $scriptDir "autostart.ps1"
$launcher = Join-Path $scriptDir "serve_launch.ps1"
$cfg = Join-Path (Split-Path $scriptDir -Parent) ".mlga_root"

function Say($msg) { Write-Output $msg }
function Step($n, $msg) { Write-Output ("`n[{0}] {1}" -f $n, $msg) }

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

function Resolve-Python {
    if ($env:MLGA_PYTHON -and [System.IO.File]::Exists($env:MLGA_PYTHON)) { return $env:MLGA_PYTHON }
    foreach ($c in @("C:\Program Files\Python312\python.exe",
                     "C:\Program Files\Python311\python.exe",
                     "C:\Program Files\Python310\python.exe",
                     (Join-Path $env:LOCALAPPDATA "Programs\Python\Python312\python.exe"),
                     (Join-Path $env:LOCALAPPDATA "Programs\Python\Python311\python.exe"))) {
        if ($c -and [System.IO.File]::Exists($c)) { return $c }
    }
    foreach ($n in @("python", "python3", "py")) {
        $cmd = Get-Command $n -ErrorAction SilentlyContinue
        if ($cmd -and $cmd.Source) { return $cmd.Source }
    }
    return ""
}

function Test-HasDb($p) { return [System.IO.File]::Exists((Join-Path $p "data\ops.db")) }

$Root = Resolve-MlgaRoot $Root
$python = Resolve-Python

Say "== 炒饭看板 · 一键部署 =="
Say ("目标中台根 : {0}" -f $Root)
Say ("中台包来源 : {0}" -f $(if ($Source) { $Source } else { "（无，用现有目录）" }))
Say ("Python     : {0}" -f $(if ($python) { $python } else { "未找到" }))
Say ("端口        : {0}" -f $Port)
if ($DryRun) { Say "模式        : DRY-RUN（不执行任何写操作）" }

if (-not $python) {
    Say "FAIL: 未找到 Python 3.8+ 解释器，请先安装或设置 MLGA_PYTHON"
    exit 1
}
if (-not [System.IO.File]::Exists($doctor)) {
    Say "FAIL: 缺少 doctor.py，skill 目录不完整: $scriptDir"
    exit 1
}

# ---------- 步骤 1：准备中台目录 ----------
Step 1 "准备中台目录"
if ($Source) {
    if (-not (Test-Path -LiteralPath $Source)) {
        Say "FAIL: 中台包来源不存在: $Source"; exit 2
    }
    if (Test-Path -LiteralPath $Root) {
        if (-not $Force) {
            Say "FAIL: 目标已存在: $Root（要继续请加 -Force，会先备份）"
            exit 2
        }
        $bak = "$Root.bak_" + (Get-Date -Format "yyyyMMddHHmmss")
        Say "  备份现有目录 → $bak"
        if (-not $DryRun) { Move-Item -LiteralPath $Root -Destination $bak -Force }
    }
    Say "  复制 $Source → $Root"
    if (-not $DryRun) {
        New-Item -ItemType Directory -Path $Root -Force | Out-Null
        if ($Source -match "\.zip$") {
            Expand-Archive -LiteralPath $Source -DestinationPath $Root -Force
            # 包内可能带一层「中台\」包装目录，解压后会多一层嵌套，这里自动拍平
            $nested = Join-Path $Root "中台"
            if ((Test-Path -LiteralPath $nested) -and (Test-HasDb $nested) -and (-not (Test-HasDb $Root))) {
                Say "  检测到包内多一层「中台」，自动拍平"
                Get-ChildItem -LiteralPath $nested -Force | ForEach-Object {
                    Move-Item -LiteralPath $_.FullName -Destination (Join-Path $Root $_.Name) -Force
                }
                Remove-Item -LiteralPath $nested -Recurse -Force
            }
            # 包内附带的 skill 与说明文件挪到中台同级，保持中台目录干净
            $parent = Split-Path $Root -Parent
            foreach ($extra in @("炒饭看板", "部署说明.txt")) {
                $p = Join-Path $Root $extra
                if (Test-Path -LiteralPath $p) {
                    $target = Join-Path $parent $extra
                    if (-not (Test-Path -LiteralPath $target)) {
                        Move-Item -LiteralPath $p -Destination $target -Force
                        Say "  $extra → $target"
                    } else {
                        Remove-Item -LiteralPath $p -Recurse -Force
                    }
                }
            }
        } else {
            $null = robocopy $Source $Root /E /XD backup /XF *.gz /NFL /NDL /NJH /NJS /NP
        }
        # 顺手留一份 skill（包内自带时）到中台同级，便于后续运维
        $kitSkill = Join-Path $Root "..\炒饭看板"
        $srcSkill = Join-Path (Split-Path $Source -Parent) "炒饭看板"
        if ((Test-Path -LiteralPath $srcSkill) -and -not (Test-Path -LiteralPath $kitSkill)) {
            Copy-Item -LiteralPath $srcSkill -Destination $kitSkill -Recurse -Force
            Remove-Item (Join-Path $kitSkill ".mlga_root") -Force -ErrorAction SilentlyContinue
            Say "  已附带 skill → $kitSkill"
        }
    }
} else {
    if (-not (Test-Path -LiteralPath $Root)) {
        Say "FAIL: 目标目录不存在: $Root"
        Say "  处置: -Root 指定正确路径，或用 -Source 指向中台包"
        exit 2
    }
    Say "  使用现有目录，不复制"
}

# ---------- 步骤 2：数据完整性（关键闸）----------
Step 2 "数据完整性校验（ops.db）"
if (Test-HasDb $Root) {
    $db = Join-Path $Root "data\ops.db"
    Say ("  PASS: ops.db 存在，{0:N1} MB" -f ((Get-Item $db).Length / 1MB))
} else {
    Say "  FAIL: 缺 data\ops.db —— 业务库不进公开仓库，必须单独搬运"
    Say "  处置: 用 -Source 指向含 ops.db 的中台包（内网私发包 / U 盘 / 私有仓库），"
    Say "        或手工把 ops.db 放到 $Root\data\ 后重跑本脚本"
    Say "  注意: 没有 ops.db 时看板只能显示空态，不得对外声称已部署完成"
    exit 1
}

# ---------- 步骤 3：环境自检 ----------
Step 3 "环境自检（doctor.py）"
if ($DryRun) {
    Say "  将执行: $python $doctor --root `"$Root`""
} else {
    & $python $doctor --root $Root
    if ($LASTEXITCODE -ne 0) {
        Say "FAIL: 自检未通过，按上面 FAIL 项修完再重跑"
        exit 1
    }
}

# ---------- 步骤 4：开机自启 ----------
Step 4 "开机自启"
if ($NoAutostart) {
    Say "  跳过（-NoAutostart）"
} elseif ($DryRun) {
    Say "  将执行: autostart.ps1 -Action install -Root `"$Root`" -Port $Port"
} else {
    & powershell -NoProfile -ExecutionPolicy Bypass -File $autostart -Action install -Root $Root -Port $Port
    if ($LASTEXITCODE -ne 0) {
        Say "FAIL: 自启安装失败"; exit 1
    }
}

# ---------- 步骤 5：起服务 ----------
Step 5 "拉起看板服务"
if ($NoService) {
    Say "  跳过（-NoService）"
} elseif ($DryRun) {
    Say "  将执行: serve_launch.ps1 -Root `"$Root`" -Port $Port"
} else {
    & powershell -NoProfile -ExecutionPolicy Bypass -File $launcher -Root $Root -Port $Port
}

# ---------- 收尾 ----------
Step 6 "部署结果"
if ($DryRun) {
    Say "  DRY-RUN 结束，未做任何写操作"
    exit 0
}
try {
    $r = Invoke-WebRequest -Uri "http://127.0.0.1:$Port/" -UseBasicParsing -TimeoutSec 6
    Say ("  OK: http://127.0.0.1:{0}/  HTTP {1}  {2} B" -f $Port, $r.StatusCode, $r.RawContentLength)
    Say ("  局域网: http://{0}:{1}/（若已放通防火墙）" -f $env:COMPUTERNAME, $Port)
} catch {
    Say ("  WARN: 服务未通过 HTTP 校验: {0}" -f $_.Exception.Message)
    Say "  排查: <中台根>\backup\serve_log.txt 与 serve_err.log"
    exit 1
}
Say ""
Say "后续日常: 数据更新后跑 dashboard_refresh.py → autostart.ps1 -Action status 确认在跑"
exit 0
