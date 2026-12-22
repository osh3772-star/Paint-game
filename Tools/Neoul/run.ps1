# Runs one of the scripts in this folder in background Blender with a private profile.
# Without the private profile, a factory-startup run removes the libraries of installed Blender extensions.
param([Parameter(Mandatory)][string]$Script, [Parameter(ValueFromRemainingArguments)][string[]]$Rest)
$env:BLENDER_USER_RESOURCES = Join-Path $env:TEMP 'neoul-blender-profile'
New-Item -ItemType Directory -Force $env:BLENDER_USER_RESOURCES | Out-Null
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P (Join-Path $PSScriptRoot $Script) -- @Rest
exit $LASTEXITCODE
