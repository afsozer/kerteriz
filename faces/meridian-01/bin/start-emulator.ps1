$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$logs = Join-Path $project 'logs'
New-Item -ItemType Directory -Path $logs -Force | Out-Null
$adb = 'C:\Android\Sdk\platform-tools\adb.exe'
if ((& $adb devices) -match 'emulator-5580') { throw 'Port 5580 already has an emulator; refusing to reuse it.' }
$process = Start-Process 'C:\Android\Sdk\emulator\emulator.exe' -ArgumentList @('-avd','WearTest','-port','5580','-no-window','-no-audio','-read-only','-no-snapshot-load','-no-snapshot-save','-memory','1024','-gpu','swiftshader_indirect') -RedirectStandardOutput (Join-Path $logs 'emulator-out.log') -RedirectStandardError (Join-Path $logs 'emulator-error.log') -PassThru
$process.Id | Set-Content (Join-Path $logs 'emulator.pid')
Write-Output "Started isolated read-only emulator PID $($process.Id), serial emulator-5580"
