param([string]$Task="Build",[string]$Label=$Task,[string[]]$Extra=@())
$ErrorActionPreference="Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
$editor="C:\Program Files\Unity\Hub\Editor\6000.3.29f1\Editor\Unity.exe"
[void](New-Item QA -ItemType Directory -Force)
$cli=@("-batchmode","-projectPath", ('"{0}"' -f $pwd.Path),"-buildTarget","Win64","-logFile",('"'+$pwd.Path+'\QA\'+$Label+'.log"'))
$isTest = $Task -in "EditMode","PlayMode"
if ($isTest) {
    # Never validate a previous run's XML after an empty filter or interrupted editor.
    $report = Join-Path $pwd.Path ("QA/unity-results-{0}.xml" -f [Guid]::NewGuid().ToString("N"))
    Write-Host "This run's NUnit report: $report"
    $cli+=@("-runTests","-testPlatform",$Task,"-testResults",('"{0}"' -f $report))
}
else {$cli+=@("-executeMethod","Workshop.$Task"); if ($Task -notin "Install","Probe") {$cli+="-quit"}}
$p=Start-Process -FilePath $editor -ArgumentList ($cli+$Extra) -WindowStyle Hidden -PassThru -Wait
Get-Content "QA/$Label.log" | Select-String 'error CS|Exception:|Shader error|warning CS|^RESULT|^DRIFT|Build completed' | Select-Object -Last 25 | ForEach-Object Line
if(Select-String -Path "QA/$Label.log" -Pattern "Shader error in 'Drift/" -Quiet){throw "Shader failure. See QA/$Label.log"}
if ($p.ExitCode -ne 0) {throw "Unity exit $($p.ExitCode). See QA/$Label.log"}

if ($isTest) {
    if (-not (Test-Path -LiteralPath $report -PathType Leaf)) {throw "No NUnit report produced by this run. See QA/$Label.log"}
    $xml = New-Object System.Xml.XmlDocument
    $xml.XmlResolver = $null
    $xml.Load($report)
    # Ignored cases may coexist with passes. Skipped-only, inconclusive and empty runs are not a pass.
    $pass = "/test-run[@result='Passed' and .//test-case[@result='Passed'] and not(.//test-case[not(@result='Passed' or @result='Skipped')])]"
    if (-not $xml.SelectSingleNode($pass)) {throw "No passing suite with executed cases. Inspect $report"}
    Move-Item -LiteralPath $report -Destination (Join-Path $pwd.Path "QA/$Label.xml") -Force
}
