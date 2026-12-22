param([Parameter(ValueFromRemainingArguments)][string[]]$Rest)
$env:BLENDER_USER_RESOURCES = Join-Path $env:TEMP 'neoul-blender-profile'
New-Item -ItemType Directory -Force $env:BLENDER_USER_RESOURCES | Out-Null
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P (Join-Path $PSScriptRoot "harbour.py") -- @Rest
exit $LASTEXITCODE
