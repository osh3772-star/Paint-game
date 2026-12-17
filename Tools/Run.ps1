param([string]$Task="Build",[string]$Label=$Task,[string[]]$Extra=@())
$ErrorActionPreference="Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
$editor="C:\Program Files\Unity\Hub\Editor\6000.3.29f1\Editor\Unity.exe"
[void](New-Item QA -ItemType Directory -Force)
$cli=@("-batchmode","-projectPath", ('"{0}"' -f $pwd.Path),"-buildTarget","Win64","-logFile",('"'+$pwd.Path+'\QA\'+$Label+'.log"'))
if ($Task -in "EditMode","PlayMode") {$cli+=@("-runTests","-testPlatform",$Task,"-testResults","QA/$Label.xml")}
else {$cli+=@("-executeMethod","Workshop.$Task"); if ($Task -notin "Install","Probe") {$cli+="-quit"}}
$p=Start-Process -FilePath $editor -ArgumentList ($cli+$Extra) -WindowStyle Hidden -PassThru -Wait
Get-Content "QA/$Label.log" | Select-String 'error CS|Exception:|Shader error|warning CS|^RESULT|^DRIFT|Build completed' | Select-Object -Last 25 | ForEach-Object Line
if(Select-String -Path "QA/$Label.log" -Pattern "Shader error in 'Drift/" -Quiet){throw "Shader failure. See QA/$Label.log"}
if ($p.ExitCode -ne 0) {throw "Unity exit $($p.ExitCode). See QA/$Label.log"}


