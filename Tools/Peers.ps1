param([ValidateRange(2,10)][int]$Count=2,[string]$Tag='party',[string]$Options='', [int]$Timeout=300)
$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
[void](New-Item QA -ItemType Directory -Force)
$players=@()
if(Test-Path "QA/$Tag.join") {Remove-Item -LiteralPath "QA/$Tag.join"}
$folder=$env:JD_OUT ?? "Builds/Windows"
for ($i=0;$i -lt $Count;$i++) {
    $log=Join-Path $pwd "QA/$Tag-$i.log"
    $argsList="-batchmode -nographics -logFile `"$log`" -jdPeer $i -jdCount $Count -jdTag $Tag $Options"
    $players+=Start-Process -FilePath "$folder/JellyDrift.exe" -ArgumentList $argsList -WindowStyle Hidden -PassThru
}
$end=(Get-Date).AddSeconds($Timeout)
foreach ($p in $players) {
    if (!$p.WaitForExit([math]::Max(0,[int]($end-(Get-Date)).TotalMilliseconds))) {
        foreach ($q in $players) { if (!$q.HasExited) {$q.Kill()} }
        throw "QA clients timed out"
    }
}
$results=Get-ChildItem QA -Filter "$Tag-*.log" | Select-String 'RESULT ' | ForEach-Object Line
$results
if($results.Count -ne $Count -or ($results | Sort-Object -Unique).Count -ne 1) { throw 'Result mismatch' }

