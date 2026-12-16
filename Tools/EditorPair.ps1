param([int]$Duration=18,[int]$Delay=150,[int]$Cloud=0)
$ErrorActionPreference="Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
$unity="C:\Program Files\Unity\Hub\Editor\6000.3.29f1\Editor\Unity.exe"
$other=Join-Path $pwd "QA/SecondEditor"
[void](New-Item -ItemType Directory -Path $other -Force)
if((Test-Path "$other/Temp/UnityLockfile") -or (Test-Path Temp/UnityLockfile)){throw "Project in use"}
foreach ($part in "Assets","Packages","ProjectSettings") {
    Copy-Item -LiteralPath $part -Destination $other -Recurse -Force
}
$meet=Join-Path $pwd ("QA/editor-"+[guid]::NewGuid().ToString("N")+".join")
function Start-TestEditor([int]$id,[string]$path) {
    $extra="-batchmode -nographics -projectPath `"$path`" -logFile `"$pwd/QA/pair-$id.log`" -executeMethod Workshop.Probe -jdPeer $id -jdCount 2 -jdMeet `"$meet`" -jdDelay $Delay -jdDuration $Duration -jdCloud $Cloud"
    Start-Process $unity -ArgumentList $extra -WindowStyle Hidden -PassThru
}
$a=Start-TestEditor 0 $other
$limit=(Get-Date).AddMinutes(8)
while(!(Test-Path $meet) -and !$a.HasExited -and (Get-Date) -lt $limit) {Start-Sleep -Seconds 2}
if(!(Test-Path $meet)) {if(!$a.HasExited){$a.Kill()};throw "First editor failed"}
while((Test-Path "Temp/UnityLockfile") -and (Get-Date) -lt $limit) {Start-Sleep -Seconds 1}
$b=Start-TestEditor 1 $pwd.Path
foreach($process in $a,$b) {
    if(!$process.WaitForExit(($Duration+125)*1000)) {
        foreach($peer in $a,$b){if(!$peer.HasExited){$peer.Kill()}}
        throw "Editor timeout"
    }
}
$results=Get-ChildItem QA/pair-*.log | Select-String "^RESULT " | ForEach-Object Line
$results
if($results.Count -ne 2 -or $results[0] -ne $results[1]) {throw "Editor mismatch"}
