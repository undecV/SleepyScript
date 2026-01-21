# Twinkle Tray
$brightness = 100
Write-Output "🔆 Setting brightness to $($brightness)."
Start-Process "$env:LOCALAPPDATA\Programs\twinkle-tray\Twinkle Tray.exe" `
    -ArgumentList "--All", "--Set=$($brightness)" `
    -RedirectStandardOutput "NUL"


# G-Helper shortcut that set PC to "Balanced" mode
# `(New-Object -ComObject WScript.Shell).SendKeys("^+%{F17}")`
# But, there is no F17 for SendKeys :(
function Invoke-AhkSendKey {
    param(
        [Parameter(Mandatory, Position = 0)]
        [string]$Keys,

        [Parameter()]
        [string]$AhkExe = "C:\Program Files\AutoHotkey\v2\AutoHotkey.exe"
    )

    if (-not (Test-Path $AhkExe)) {
        throw "AutoHotkey executable not found: ""$AhkExe""."
    }

    $uuid = [guid]::NewGuid().ToString("N")
    $ahk = Join-Path $env:TEMP ("oneshot_" + $uuid + ".ahk")

    try {
        "Send ""$Keys""" | Set-Content -Path $ahk -Encoding UTF8
        Start-Process -FilePath $AhkExe -ArgumentList $ahk -Wait -NoNewWindow
    }
    finally {
        Remove-Item $ahk -Force -ErrorAction SilentlyContinue
    }
}

Write-Output "🛫 Setting power mode to ""BALANCED""."
Invoke-AhkSendKey "^+!{F17}"


# Fullscreen Browsers
$pidFile = Join-Path $env:TEMP "sleepy.pids"

if (Test-Path $pidFile) {
    $pids = Get-Content $pidFile -Raw | ConvertFrom-Json
    Write-Output "📖 Read PIDs from ""$($pidFile)"": [$($pids -join ', ')]"
    foreach ($pid_ in $pids) {
        Write-Output "💢 Stopping PID: $($pid_)."
        try {
            Stop-Process -Id $pid_ -Force -ErrorAction Stop
            Write-Output "❌ Stopped PID: $($pid_)."
        } catch {
            Write-Output "⁉️ Could not stop PID: $($pid_). It may have already exited."
        }
    }
    Remove-Item $pidFile -Force
} else {
    Write-Output "❔ PID file not found: ""$($pidFile)""."
    Write-Output "🤷 Nothing to close."
}

Write-Output "✅ Resume routine completed."
Start-Sleep -Seconds 5
