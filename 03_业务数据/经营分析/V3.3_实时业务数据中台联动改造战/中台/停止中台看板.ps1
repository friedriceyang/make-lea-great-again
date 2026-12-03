# Stop the middle platform local server on the fixed port.
$ErrorActionPreference = 'SilentlyContinue'
$Port = 8899
$conns = Get-NetTCPConnection -LocalPort $Port -State Listen
if (-not $conns) {
    Write-Host "No middle platform server is running on port $Port."
    return
}
$conns | ForEach-Object {
    Stop-Process -Id $_.OwningProcess -Force
}
Write-Host "Middle platform server stopped (port $Port)."
