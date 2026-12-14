# 炒饭看板 · 开机自启（免管理员，登录即拉起中台看板服务）
#
# 用法:
#   powershell -ExecutionPolicy Bypass -File autostart.ps1 -Action install
#   powershell -ExecutionPolicy Bypass -File autostart.ps1 -Action status
#   powershell -ExecutionPolicy Bypass -File autostart.ps1 -Action uninstall
#   powershell -ExecutionPolicy Bypass -File autostart.ps1 -Action test
#
# 机制: 在「启动」文件夹放一个快捷方式（.lnk，路径按 Unicode 存储，中文目录安全），
#       登录后以隐藏窗口调用 serve_launch.ps1。不弹黑窗、不需管理员、不装系统服务。
#       install 同时把中台根写入用户级环境变量 MLGA_ROOT 与 skill 内 .mlga_root，
#       供其他 agent / 脚本直接复用；中台搬迁后重跑一次 install 即可。

param(
    [ValidateSet("install", "uninstall", "status", "test")]
    [string]$Action = "status",
    [string]$Root = "",
    [int]$Port = 8899
)

$ErrorActionPreference = "Continue"

$scriptDir = $PSScriptRoot
$launcher = Join-Path $scriptDir "serve_launch.ps1"
$startup = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\Startup"
$lnk = Join-Path $startup "MLGA_中台看板.lnk"
$vbs = Join-Path $startup "MLGA_中台看板.vbs"
$cfg = Join-Path (Split-Path $scriptDir -Parent) ".mlga_root"

function Resolve-MlgaRoot {
    param([string]$Given)
    if ($Given) { return $Given }
    if ($env:MLGA_ROOT) { return $env:MLGA_ROOT }
    if (Test-Path $cfg) {
        $line = (Get-Content $cfg -Encoding UTF8 -TotalCount 1)
        if ($line -and $line.Trim()) { return $line.Trim() }
    }
    return "D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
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

switch ($Action) {

    "install" {
        if (-not (Test-Path $launcher)) {
            Write-Output "ERROR: 缺少 serve_launch.ps1: $launcher"
            exit 1
        }
        if (-not (Test-Path (Join-Path $Root "serve.py"))) {
            Write-Output "ERROR: 中台根不对，找不到 serve.py: $Root"
            Write-Output "处置: -Root 指定正确路径"
            exit 1
        }
        if (-not (Test-Path $startup)) { New-Item -ItemType Directory -Path $startup -Force | Out-Null }

        # 接管历史启动项：指向同一中台的旧快捷方式先备份再移除，避免双启动竞争
        $hist = Join-Path $Root "backup"
        if (-not (Test-Path $hist)) { New-Item -ItemType Directory -Path $hist -Force | Out-Null }
        Get-ChildItem $startup -Filter *.lnk -ErrorAction SilentlyContinue | ForEach-Object {
            if ($_.Name -eq "MLGA_中台看板.lnk") { return }
            try {
                $s = (New-Object -ComObject WScript.Shell).CreateShortcut($_.FullName)
                if ($s.TargetPath -match "powershell" -and $s.Arguments -match [regex]::Escape($Root)) {
                    $dst = Join-Path $hist ("legacy_autostart_{0}_{1}" -f (Get-Date -Format "yyyyMMdd"), $_.Name)
                    Copy-Item $_.FullName $dst -Force
                    Remove-Item $_.FullName -Force
                    Write-Output "已接管历史启动项: $($_.Name)  (备份 $dst)"
                }
            } catch {}
        }
        if (Test-Path $vbs) { Remove-Item $vbs -Force }

        $ps = Join-Path $env:SystemRoot "System32\WindowsPowerShell\v1.0\powershell.exe"
        $argsLine = '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "{0}" -Root "{1}" -Port {2}' -f $launcher, $Root, $Port
        $sh = New-Object -ComObject WScript.Shell
        $sc = $sh.CreateShortcut($lnk)
        $sc.TargetPath = $ps
        $sc.Arguments = $argsLine
        $sc.WorkingDirectory = $scriptDir
        $sc.WindowStyle = 7
        $sc.Description = "MLGA 中台看板 · 登录自启"
        $sc.Save()

        Set-Content -Path $cfg -Value $Root -Encoding UTF8
        [Environment]::SetEnvironmentVariable("MLGA_ROOT", $Root, "User")
        $env:MLGA_ROOT = $Root

        Write-Output "OK: 已安装开机自启"
        Write-Output "  启动项: $lnk"
        Write-Output "  中台根: $Root"
        Write-Output "  已写入 MLGA_ROOT 用户环境变量 与 $cfg"
        Write-Output "  下次登录自动拉起 http://127.0.0.1:$Port/"
        Write-Output "  立即验证: autostart.ps1 -Action test"
        exit 0
    }

    "uninstall" {
        if (Test-Path $lnk) { Remove-Item $lnk -Force; Write-Output "已删除启动项: $lnk" }
        else { Write-Output "启动项不存在，无需删除" }
        if (Test-Path $vbs) { Remove-Item $vbs -Force; Write-Output "已删除遗留 .vbs: $vbs" }
        if (Test-Path $cfg) { Remove-Item $cfg -Force; Write-Output "已删除 $cfg" }
        [Environment]::SetEnvironmentVariable("MLGA_ROOT", $null, "User")
        Write-Output "已清除 MLGA_ROOT 用户环境变量"
        Write-Output "提示: 已在运行的服务进程需手动结束（python serve.py），本操作不杀进程"
        exit 0
    }

    "status" {
        $installed = Test-Path $lnk
        $alive = Test-Port $Port
        $http = "未运行"
        if ($alive) {
            try {
                $r = Invoke-WebRequest -Uri "http://127.0.0.1:$Port/" -UseBasicParsing -TimeoutSec 5
                $http = "HTTP $($r.StatusCode) ｜ $($r.RawContentLength) B"
            } catch { $http = "端口已开但 HTTP 未就绪" }
        }
        Write-Output "== 中台看板自启状态 =="
        Write-Output ("开机自启   : {0}" -f $(if ($installed) { "已安装 → $lnk" } else { "未安装" }))
        if ($installed) {
            try {
                $s = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)
                Write-Output ("启动目标   : {0}" -f $s.Arguments)
            } catch {}
        }
        Write-Output ("用户环境量 : MLGA_ROOT={0}" -f ([Environment]::GetEnvironmentVariable("MLGA_ROOT", "User")))
        Write-Output ("当前中台根 : {0}" -f $Root)
        Write-Output ("服务 {0}    : {1}" -f $Port, $http)
        if ($installed -and $alive -and $http -match "HTTP 200") { exit 0 }
        if (-not $installed) { exit 2 }
        exit 3
    }

    "test" {
        Write-Output "== 立即拉起一次（等同登录触发）=="
        & powershell -NoProfile -ExecutionPolicy Bypass -File $launcher -Root $Root -Port $Port
        exit $LASTEXITCODE
    }
}
