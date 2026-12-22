param([ValidateRange(2,10)][int]$Count=2,[string]$Tag='party',[string]$Options='', [int]$Timeout=300)
$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
[void](New-Item QA -ItemType Directory -Force)
$players=@()
if($Tag -notmatch '^[A-Za-z0-9_-]+$') {throw "Invalid QA tag"}
foreach($ext in @('', '.live','.event')) {
    $path=Join-Path $pwd "QA/$Tag.join$ext"
    if(Test-Path -LiteralPath $path) {Remove-Item -LiteralPath $path}
}
$logs=@()
$folder=if($env:JD_OUT){$env:JD_OUT}else{"Builds/Windows"}
for ($i=0;$i -lt $Count;$i++) {
    $log=Join-Path $pwd "QA/$Tag-$i.log"
    $logs+=$log
    $argsList="-batchmode -nographics -logFile `"$log`" -jdPeer $i -jdCount $Count -jdTag $Tag $Options"
    $players+=Start-Process -FilePath "$folder/JellyDrift.exe" -ArgumentList $argsList -WindowStyle Hidden -PassThru
    [void]$players[-1].Handle
}
$end=(Get-Date).AddSeconds($Timeout)
foreach ($p in $players) {
    if (!$p.WaitForExit([math]::Max(0,[int]($end-(Get-Date)).TotalMilliseconds))) {
        foreach ($q in $players) { if (!$q.HasExited) {$q.Kill()} }
        throw "QA clients timed out"
    }
}
$failed=@($players|Where-Object ExitCode -ne 0)
$results=@(Select-String -LiteralPath $logs -Pattern '^RESULT ' | ForEach-Object Line)
$early=@(Select-String -LiteralPath $logs -Pattern '^EXPECTED ' | ForEach-Object Line)
$results|Select-Object -First 1
$early
if($failed.Count) {throw ("Nonzero exits "+ ($failed.ExitCode -join ","))}
if($Options -match '-jdOld |-jdHostLeave ') {
    if($early.Count -ne $Count){throw 'Missing dismissal'}
} else {
    $expected=$Count
    if($Options -match '-jdDrop ') { $expected--; if($early.Count -ne 1) {throw 'Missing dropout'} }
    if($results.Count -ne $expected -or @($results|Sort-Object -Unique).Count -ne 1){throw 'Result mismatch'}
    if($Options -match '-jdLate ([0-9]+)') {
        $num=[int]$Matches[1]
        if(@(Select-String -LiteralPath $logs -Pattern '^DRIFT caught up seat=[89] ').Count -lt $num){throw 'Missing late spectator'}
    }
    if($Options -match '-jdBreak ([0-9]+)' -and !(Select-String -LiteralPath $logs -Pattern '^DRIFT caught up seat=[1-7] ' -Quiet)){throw 'Missing rejoin'}
    if($Options -match '-jdRounds ([0-9]+)') {
        $roundCount=[int]$Matches[1]
        $lines=@(Select-String -LiteralPath $logs -Pattern '^REPLAY ')
        if($lines.Count -ne ($roundCount-1)*$expected){throw 'Missing rematch logs'}
        $grouped=@($lines | Group-Object Line | Where-Object {($_.Count % $expected) -ne 0})
        if($grouped.Count){throw 'Rematch mismatch'}
    }
}
if(Select-String -LiteralPath $logs -Pattern 'Exception:|^Score mismatch|^Error:|^Reconnect failed|^Error while sending' -Quiet) {throw 'Unexpected peer error'}
Write-Output "VERIFIED $Tag peers=$Count joined=$($results.Count) expectedExits=$($early.Count)"

