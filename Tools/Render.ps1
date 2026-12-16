param([string]$Tag="Review",[string]$Options="",[int]$Timeout=265)
$ErrorActionPreference="Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
[void](New-Item QA -ItemType Directory -Force)
$folder=$env:JD_OUT ?? "Builds/Windows"
$log=Join-Path $pwd "QA/$Tag.log"
$images=Join-Path $pwd "QA/$Tag"
$cli="-batchmode -force-d3d11 -screen-width 1920 -screen-height 1080 -screen-fullscreen 0 -logFile `"$log`" -jdRound `"$images`" $Options"
$game=Start-Process "$folder/JellyDrift.exe" -ArgumentList $cli -WindowStyle Hidden -PassThru
if(!$game.WaitForExit($Timeout*1000)) {$game.Kill();throw "Graphics run timed out"}
Select-String -Path $log -Pattern '^RESULT|^DRIFT|Exception:|Shader error' | Select-Object -Last 20 | ForEach-Object Line
if($game.ExitCode -ne 0) {throw "Graphics run failed"}
if (!(Test-Path "$images-end.png")) {throw "No capture"}
