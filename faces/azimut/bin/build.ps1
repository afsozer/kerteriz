param([string]$Src='src',[string]$Name='azimut-01')
$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$source = Join-Path $project $Src
$output = Join-Path $project 'build'
$sdk = if ($env:ANDROID_HOME) { $env:ANDROID_HOME } else { 'C:\Android\Sdk' }
$tools = Join-Path $sdk 'build-tools\36.1.0'
$platform = Join-Path $sdk 'platforms\android-36\android.jar'
$keystore = Join-Path $env:USERPROFILE '.android\debug.keystore'
New-Item -ItemType Directory -Path $output -Force | Out-Null
function Run-Checked([string]$binary, [string[]]$arguments) {
  & $binary @arguments
  if ($LASTEXITCODE -ne 0) { throw "$binary exited with code $LASTEXITCODE" }
}
Run-Checked "$tools\aapt2.exe" @('compile','--dir',"$source\res",'-o',"$output\compiled.zip")
Run-Checked "$tools\aapt2.exe" @('link','-o',"$output\unsigned.apk",'-I',$platform,'--manifest',"$source\AndroidManifest.xml",'--auto-add-overlay',"$output\compiled.zip")
Run-Checked "$tools\zipalign.exe" @('-f','-p','4',"$output\unsigned.apk","$output\aligned.apk")
Run-Checked "$tools\apksigner.bat" @('sign','--ks',$keystore,'--ks-key-alias','androiddebugkey','--ks-pass','pass:android','--key-pass','pass:android','--out',"$output\$Name.apk","$output\aligned.apk")
Run-Checked "$tools\apksigner.bat" @('verify','--verbose',"$output\$Name.apk")
Run-Checked "$tools\aapt2.exe" @('dump','badging',"$output\$Name.apk")
Get-Item "$output\$Name.apk" | Select-Object FullName,Length,LastWriteTimeUtc
Get-FileHash "$output\$Name.apk" -Algorithm SHA256 | Select-Object Hash
