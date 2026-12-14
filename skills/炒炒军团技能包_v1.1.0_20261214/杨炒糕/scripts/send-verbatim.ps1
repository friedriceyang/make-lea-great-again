param(
    [Parameter(Mandatory = $true)][string]$TextFile,
    [string]$Group = "",
    [switch]$DryRun
)

# 原文转发脚本：把文本文件内容逐字发到指定群，不做任何改写。
# 用法：pwsh -NoProfile -File send-verbatim.ps1 -TextFile "message.txt" -Group "目标群名" [-DryRun]
# 群名也可由环境变量 WECOM_GROUP 指定；wecom-cli 由 PATH 解析，或用环境变量 WECOM_CLI 指定路径。

$ErrorActionPreference = 'Stop'

# 目标群：参数 > 环境变量；都为空则停止，不预设任何群
if (-not $Group) { $Group = $env:WECOM_GROUP }
if (-not $Group) { throw "未指定目标群：用 -Group 传群名，或设置环境变量 WECOM_GROUP。" }

# wecom-cli：环境变量 WECOM_CLI > PATH 查找
$wecom = $env:WECOM_CLI
if (-not $wecom) {
    $cmd = Get-Command wecom-cli -ErrorAction SilentlyContinue
    if ($cmd) { $wecom = $cmd.Source }
}
if (-not $wecom) { throw "找不到 wecom-cli：请加入 PATH，或设置环境变量 WECOM_CLI 指向其可执行文件。" }

$logFile = Join-Path $PSScriptRoot 'send-verbatim.log'

function Write-Log($msg) {
    $line = "{0}  {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg
    Add-Content -LiteralPath $logFile -Value $line -Encoding utf8
}

try {
    if (-not (Test-Path -LiteralPath $TextFile)) { throw "文本文件不存在：$TextFile" }
    $content = [System.IO.File]::ReadAllText($TextFile, [System.Text.Encoding]::UTF8)
    if ([string]::IsNullOrWhiteSpace($content)) { throw "文本文件内容为空，不做发送。" }

    $sessions = (& $wecom message aibot sessions list | ConvertFrom-Json)
    $target = @($sessions.sessions | Where-Object { $_.chat_name -eq $Group })
    if ($target.Count -eq 0) { throw "未找到群【$Group】，已停止。" }
    if ($target.Count -gt 1) { throw "匹配到 $($target.Count) 个同名群，已停止，需人工确认。" }

    # 单条上限 20480 UTF-8 字节，超限按段落分条，正文不改写
    $byteLen = [System.Text.Encoding]::UTF8.GetByteCount($content)
    if ($byteLen -le 20480) {
        $chunks = @($content)
    } else {
        $chunks = @()
        $buf = ''
        foreach ($p in ($content -split "`n")) {
            $next = if ($buf) { $buf + "`n" + $p } else { $p }
            if ([System.Text.Encoding]::UTF8.GetByteCount($next) -gt 20000 -and $buf) {
                $chunks += $buf; $buf = $p
            } else { $buf = $next }
        }
        if ($buf) { $chunks += $buf }
    }
    $total = $chunks.Count

    for ($i = 0; $i -lt $total; $i++) {
        $piece = if ($total -gt 1) { "（$($i + 1)/$total）`n" + $chunks[$i] } else { $chunks[$i] }
        $body = @{
            chat_id  = $target[0].chat_id
            msg_type = 'markdown'
            markdown = @{ content = $piece }
        } | ConvertTo-Json -Depth 6 -Compress

        if ($DryRun) {
            $res = & $wecom message aibot send --json $body --dry-run
        } else {
            $res = & $wecom message aibot send --json $body
            if ($res -notmatch '"success"\s*:\s*true') { Write-Log "第 $($i + 1) 段返回异常：$res" }
        }
    }

    if ($DryRun) { Write-Log "DRY-RUN 校验通过，共 $total 段，未实际发送。" }
    else { Write-Log "已原文发送到【$Group】，共 $total 段，$byteLen 字节。" }
    Write-Output "OK chunks=$total bytes=$byteLen dryrun=$($DryRun.IsPresent)"
}
catch {
    Write-Log "执行失败：$($_.Exception.Message)"
    Write-Output "FAILED: $($_.Exception.Message)"
    exit 1
}

