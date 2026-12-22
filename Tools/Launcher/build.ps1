# Builds JellyDriftLauncher.exe with the compiler that ships with Windows.
$ErrorActionPreference="Stop"
$root=Split-Path -Parent (Split-Path -Parent $PSScriptRoot); Set-Location $root
$tmp=Join-Path $env:TEMP "jd-launcher"; [void](New-Item $tmp -ItemType Directory -Force)
Add-Type -AssemblyName System.Drawing
function Shrink($from,$to,$w,$h,$format) {
    $a=[Drawing.Image]::FromFile($from); $b=New-Object Drawing.Bitmap $w,$h; $g=[Drawing.Graphics]::FromImage($b)
    $g.InterpolationMode="HighQualityBicubic"; $g.PixelOffsetMode="HighQuality"
    $k=[Math]::Max($w/$a.Width,$h/$a.Height); $g.DrawImage($a,[single](($w-$a.Width*$k)/2),[single](($h-$a.Height*$k)/2),[single]($a.Width*$k),[single]($a.Height*$k))
    $b.Save($to,$format); $g.Dispose(); $b.Dispose(); $a.Dispose()
}
foreach($n in "Match","Campaign","Shore") {Shrink "$root\Assets\Resources\Covers\$n.jpg" "$tmp\$n.jpg" 1920 1080 ([Drawing.Imaging.ImageFormat]::Jpeg)}
Shrink "$root\Assets\Art\Pico.png" "$tmp\icon.png" 256 256 ([Drawing.Imaging.ImageFormat]::Png)
$png=[IO.File]::ReadAllBytes("$tmp\icon.png"); $w=New-Object IO.BinaryWriter ([IO.File]::Create("$tmp\icon.ico"))
$w.Write([uint16]0);$w.Write([uint16]1);$w.Write([uint16]1);$w.Write([byte]0);$w.Write([byte]0);$w.Write([byte]0);$w.Write([byte]0);$w.Write([uint16]1);$w.Write([uint16]32);$w.Write([uint32]$png.Length);$w.Write([uint32]22);$w.Write($png);$w.Close()
$r=New-Object Resources.ResourceWriter "$tmp\JellyDriftLauncher.g.resources"
foreach($p in @(@("match.jpg","$tmp\Match.jpg"),@("campaign.jpg","$tmp\Campaign.jpg"),@("shore.jpg","$tmp\Shore.jpg"),@("icon.png","$tmp\icon.png"),@("fonts/notosanskr-black.ttf","$root\Assets\Resources\Fonts\NotoSansKR-Black.ttf"))) {
    $r.AddResource($p[0],(New-Object IO.MemoryStream (,[IO.File]::ReadAllBytes($p[1]))),$true)
}
$r.Close()
$net="$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319"
& "$net\csc.exe" /nologo /codepage:65001 /optimize /target:winexe /out:JellyDriftLauncher.exe /win32icon:"$tmp\icon.ico" /win32manifest:Tools\Launcher\app.manifest /resource:"$tmp\JellyDriftLauncher.g.resources,JellyDriftLauncher.g.resources" /lib:"$net\WPF" /r:PresentationFramework.dll /r:PresentationCore.dll /r:WindowsBase.dll /r:System.Xaml.dll /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll Tools\Launcher\Launcher.cs
if($LASTEXITCODE) {throw "launcher did not compile"}
"LAUNCHER OK {0:N1} MB" -f ((Get-Item JellyDriftLauncher.exe).Length/1MB)
