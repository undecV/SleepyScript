# Twinkle Tray
$brightness = 0
Write-Output "🔅 Setting brightness to $($brightness)."
Start-Process "$env:LOCALAPPDATA\Programs\twinkle-tray\Twinkle Tray.exe" `
    -ArgumentList "--All", "--Set=$($brightness)" `
    -RedirectStandardOutput "NUL"


# G-Helper shortcut that set PC to "Silent" mode
Write-Output "🛬 Setting power mode to ""SILENT""."
(New-Object -ComObject WScript.Shell).SendKeys("^+%{F16}")


# Fullscreen Browsers
Write-Output "🌐 Launching fullscreen browsers."
$browsers = @(
    @{
        path = "C:\Program Files\Google\Chrome Beta\Application\chrome.exe"
        position = "-1920,0"
        app = "https://web.tabliss.io/"
    }
    @{
        path = "C:\Program Files\Google\Chrome\Application\chrome.exe"
        position = "0,0"
        app = "https://web.tabliss.io/"
    }
)
$pids = @()
$pidFile = Join-Path $env:TEMP "sleepy.pids"

if (Test-Path $pidFile) {
    Write-Output "‼️ PID file already exists: ""$($pidFile)""."
    Write-Output "🤷 Not launching browsers to avoid duplicates."
} else {
    foreach ($browser in $browsers) {
        Write-Output "🚀 Launching: ""$($browser.path)"" at ""$($browser.position)"""
        $process = Start-Process $browser.path `
            -ArgumentList "--window-position=$($browser.position)", `
                "--start-fullscreen", "--app=$($browser.app)" `
            -PassThru
        $pids += $process.Id
    }
    $pids | ConvertTo-Json | Set-Content $pidFile -Encoding utf8
    Write-Output "📝 Wrote PIDs to ""$($pidFile)""."
}

Write-Output "✅ Sleep routine completed."
Start-Sleep -Seconds 5
