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
$PyExe = 'C:\Program Files\Python312\python.exe'
if (-not (Test-Path -LiteralPath $PyExe)) { $PyExe = 'python' }
Write-Host "Starting middle platform  dir=$RootDir  port=$Port  py=$PyExe"
Start-Process $PyExe -ArgumentList @(
    '-m', 'http.server', $Port,
    '--bind', $Bind,
    '--directory', $RootDir
) -WindowStyle Hidden

# 3) Wait until ready (max 5 seconds).
$ready = $false
for ($i = 0; $i -lt 10; $i++) {
    Start-Sleep -Milliseconds 500
    if (Test-PortListening -P $Port) { $ready = $true; break }
}

if ($ready) {
    Write-Host "Middle platform ready: $Url"
    Open-Browser
} else {
    Write-Warning "Server not ready in 5s. Check Python availability and port $Port occupancy."
}
