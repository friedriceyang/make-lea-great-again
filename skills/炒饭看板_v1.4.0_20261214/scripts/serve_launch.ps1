# 炒饭看板 · 中台服务静默拉起（供开机自启调用，也可手动执行）
#
# 用法:
#   powershell -ExecutionPolicy Bypass -File serve_launch.ps1
#   powershell -ExecutionPolicy Bypass -File serve_launch.ps1 -Root "<中台根>" -Port 8899
#
# 行为: 端口已在响应 → 直接退出；否则隐藏窗口启动 serve.py，等待 HTTP 200 后退出；
#       日志写到 <中台根>\backup\serve_log.txt。不修改任何业务数据。

param(
    [string]$Root = "",
    [int]$Port = 8899,
    [int]$WaitSeconds = 25
)

$ErrorActionPreference = "Continue"

function Resolve-MlgaRoot {
    param([string]$Given)
    if ($Given) { return $Given }
    if ($env:MLGA_ROOT) { return $env:MLGA_ROOT }
    $cfg = Join-Path $PSScriptRoot "..\.mlga_root"
    if (Test-Path $cfg) {
        $line = (Get-Content $cfg -Encoding UTF8 -TotalCount 1)
        if ($line -and $line.Trim()) { return $line.Trim() }
    }
    return "D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
}

function Resolve-Python {
    # 顺序：环境变量 MLGA_PYTHON → 本机常见安装路径 → PATH 里的 python/python3/py
    # 只认「真实存在的文件」，用 .NET 判断避免 Test-Path 的相对路径越界异常
    if ($env:MLGA_PYTHON -and [System.IO.File]::Exists($env:MLGA_PYTHON)) { return $env:MLGA_PYTHON }
    $cands = @(
        "C:\Program Files\Python312\python.exe",
        "C:\Program Files\Python311\python.exe",
        "C:\Program Files\Python310\python.exe",
        (Join-Path $env:LOCALAPPDATA "Programs\Python\Python312\python.exe"),
        (Join-Path $env:LOCALAPPDATA "Programs\Python\Python311\python.exe")
    )
    foreach ($c in $cands) {
        if ($c -and [System.IO.File]::Exists($c)) { return $c }
    }
    foreach ($name in @("python", "python3", "py")) {
        $cmd = Get-Command $name -ErrorAction SilentlyContinue
        if ($cmd -and $cmd.Source) { return $cmd.Source }
    }
    return ""
}

function Test-Port {
    param([int]$P)
    try {
        $c = New-Object System.Net.Sockets.TcpClient
        $c.Connect("127.0.0.1", $P)
        $c.Close()
        return $true
    } catch { return $false }
}

$Root = Resolve-MlgaRoot $Root
$serve = Join-Path $Root "serve.py"
$backup = Join-Path $Root "backup"
$log = Join-Path $backup "serve_log.txt"

if (-not (Test-Path $serve)) {
    Write-Output "ERROR: 找不到 serve.py，中台根可能不对: $Root"
    exit 1
}
if (-not (Test-Path $backup)) { New-Item -ItemType Directory -Path $backup -Force | Out-Null }

if (Test-Port $Port) {
    Write-Output "SKIP: 端口 $Port 已在服务，无需拉起"
    exit 0
}

$python = Resolve-Python $Root
if (-not $python) {
    Add-Content -Path $log -Encoding UTF8 -Value ("[{0}] ERROR 未找到 Python 解释器" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"))
    Write-Output "ERROR: 未找到 Python 解释器"
    exit 1
}

$stamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Add-Content -Path $log -Encoding UTF8 -Value ("[{0}] 启动 serve.py  根:{1}  端口:{2}  解释器:{3}" -f $stamp, $Root, $Port, $python)

Start-Process -FilePath $python `
    -ArgumentList @($serve, "$Port", "--bind", "0.0.0.0", "--directory", $Root) `
    -WorkingDirectory $Root `
    -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $backup "serve_out.log") `
    -RedirectStandardError (Join-Path $backup "serve_err.log")

for ($i = 0; $i -lt $WaitSeconds; $i++) {
    Start-Sleep -Seconds 1
    if (Test-Port $Port) {
        try {
            $resp = Invoke-WebRequest -Uri "http://127.0.0.1:$Port/" -UseBasicParsing -TimeoutSec 5
            Add-Content -Path $log -Encoding UTF8 -Value ("[{0}] OK  HTTP {1}  {2} B" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $resp.StatusCode, $resp.RawContentLength)
            Write-Output "OK: http://127.0.0.1:$Port/ HTTP $($resp.StatusCode) $($resp.RawContentLength) B"
            exit 0
        } catch {
            Add-Content -Path $log -Encoding UTF8 -Value ("[{0}] WARN 端口已开但 HTTP 未就绪: {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $_.Exception.Message)
        }
    }
}

Add-Content -Path $log -Encoding UTF8 -Value ("[{0}] TIMEOUT {1}s 内未就绪，见 serve_err.log" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $WaitSeconds)
Write-Output "TIMEOUT: 服务未在 $WaitSeconds 秒内就绪，检查 backup\serve_err.log"
exit 1
