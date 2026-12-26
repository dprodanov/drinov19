$ErrorActionPreference = "Stop"

foreach ($root in @("$env:APPDATA\MiKTeX", "$env:LOCALAPPDATA\MiKTeX")) {
    if (Test-Path $root) {
        Get-ChildItem $root -Recurse -Include "t2aext*","donor-*","latin-*","drinov19*" -ErrorAction SilentlyContinue |
            Remove-Item -Force -Recurse -ErrorAction SilentlyContinue
    }
}

$TexmfHome = Join-Path $env:APPDATA "MiKTeX"

$Dirs = @{
    tex   = Join-Path $TexmfHome "tex\latex\drinov19"
    tfm   = Join-Path $TexmfHome "fonts\tfm\public\drinov19"
    vf    = Join-Path $TexmfHome "fonts\vf\public\drinov19"
    type1 = Join-Path $TexmfHome "fonts\type1\public\drinov19"
    enc   = Join-Path $TexmfHome "fonts\enc\dvips\drinov19"
    map   = Join-Path $TexmfHome "fonts\map\dvips\drinov19"
}

foreach ($d in $Dirs.Values) {
    New-Item -ItemType Directory -Path $d -Force | Out-Null
}

Copy-Item (Join-Path $PSScriptRoot "drinov19.sty"),
          (Join-Path $PSScriptRoot "t2aextenc.def"),
          (Join-Path $PSScriptRoot "t2aextcmr.fd") -Destination $Dirs.tex -Force
if (Test-Path (Join-Path $PSScriptRoot "t2aextcmtt.fd")) {
    Copy-Item (Join-Path $PSScriptRoot "t2aextcmtt.fd") -Destination $Dirs.tex -Force
}

Copy-Item (Join-Path $PSScriptRoot "t2aext-*.tfm") -Destination $Dirs.tfm -Force
Copy-Item (Join-Path $PSScriptRoot "t2aext-*.vf") -Destination $Dirs.vf -Force
Copy-Item (Join-Path $PSScriptRoot "drinov19-*.pfb") -Destination $Dirs.type1 -Force
Copy-Item (Join-Path $PSScriptRoot "t2aext*.enc") -Destination $Dirs.enc -Force
Copy-Item (Join-Path $PSScriptRoot "t2aext.map") -Destination $Dirs.map -Force

$updmapCfg = Join-Path $TexmfHome "miktex\config\updmap.cfg"
New-Item -ItemType Directory -Path (Split-Path $updmapCfg) -Force | Out-Null
$cfgContent = if (Test-Path $updmapCfg) { Get-Content $updmapCfg -Raw } else { "" }
if ($cfgContent -notmatch "Map t2aext\.map") {
    Add-Content -Path $updmapCfg -Value "`nMap t2aext.map" -Encoding ASCII
}

& initexmf --update-fndb
& initexmf --mkmaps

Write-Host "Installed native drinov19 fonts into $TexmfHome" -ForegroundColor Green