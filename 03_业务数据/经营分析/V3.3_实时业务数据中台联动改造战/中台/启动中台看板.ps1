# ChaoChao Legion OPS Middle Platform - fixed-address launcher
# Fixed URL: http://127.0.0.1:8899/
# Upgrades only replace files inside this directory; the address stays the same.
# -NoBrowser : start the service only, do not open the browser (used by autostart task).

param([switch]$NoBrowser)

$ErrorActionPreference = 'Stop'

# ---- Fixed config (do not change unless you want another port) ----
$Port    = 8899
# 0.0.0.0 = listen on all network cards so phones/other devices on the same LAN can open it.
$Bind    = '0.0.0.0'
# Local browser always opens via loopback (0.0.0.0 cannot be opened directly in a browser).
$Url     = "http://127.0.0.1:${Port}/"
$RootDir = $PSScriptRoot

function Get-LanIp {
    $addr = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
        Where-Object { $_.IPAddress -match '^(192\.168\.|10\.|172\.(1[6-9]|2\d|3[01])\.)' } |
        Select-Object -First 1
    if ($addr) { return $addr.IPAddress } else { return $null }
}

function Test-PortListening {
    param([int]$P)
    $c = Get-NetTCPConnection -LocalPort $P -State Listen -ErrorAction SilentlyContinue
    return [bool]$c
}

function Open-Browser {
    if (-not $NoBrowser) { Start-Process $Url }
}

# 1) Port already listening: server is running, do not start a second one.
if (Test-PortListening -P $Port) {
    Write-Host "Middle platform already running: $Url"
    Open-Browser
    return
}

# 2) Start local static server as a hidden background process.
# Prefer the standalone Python install by absolute path, so the service does
# not depend on the Doubao sandbox runtime PATH and is not reaped with it.
# serve.py 在标准 http.server 之上加了 gzip 预压缩（首屏 749KB -> 144KB）；
# 若它起不来，自动回退到原生 http.server，保证看板永远能打开。
$PyExe = 'C:\Program Files\Python312\python.exe'
if (-not (Test-Path -LiteralPath $PyExe)) { $PyExe = 'python' }
$ServePy = Join-Path $RootDir 'serve.py'
Write-Host "Starting middle platform  dir=$RootDir  port=$Port  py=$PyExe"

function Wait-Ready {
    param([int]$P)
    for ($i = 0; $i -lt 10; $i++) {
        Start-Sleep -Milliseconds 500
        if (Test-PortListening -P $P) { return $true }
    }
    return $false
}

function Start-PlainServer {
    Start-Process $PyExe -ArgumentList @(
        '-m', 'http.server', $Port,
        '--bind', $Bind,
        '--directory', $RootDir
    ) -WindowStyle Hidden
}

$ready = $false
$pyOk = ($PyExe -eq 'python') -or (Test-Path -LiteralPath $PyExe)
if ((Test-Path -LiteralPath $ServePy) -and $pyOk) {
    try {
        $proc = Start-Process $PyExe -ArgumentList @(
            $ServePy, $Port,
            '--bind', $Bind,
            '--directory', $RootDir
        ) -WindowStyle Hidden -PassThru
        $ready = Wait-Ready -P $Port
        if (-not $ready) {
            Write-Warning "serve.py 未能在 5s 内就绪，回退标准 http.server。"
            try { Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue } catch {}
            Start-PlainServer
            $ready = Wait-Ready -P $Port
        }
    } catch {
        Write-Warning "serve.py 启动异常（$($_.Exception.Message)），回退标准 http.server。"
        Start-PlainServer
        $ready = Wait-Ready -P $Port
    }
} else {
    Start-PlainServer
    $ready = Wait-Ready -P $Port
}

if ($ready) {
    Write-Host "Middle platform ready: $Url"
    Open-Browser
} else {
    Write-Warning "Server not ready in 5s. Check Python availability and port $Port occupancy."
}
