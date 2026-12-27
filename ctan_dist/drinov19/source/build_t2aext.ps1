$ErrorActionPreference = "Stop"

Write-Host "=== 1. Exporting clean Type 1 PFB + AFM from Unicode TemporaLGCUni ===" -ForegroundColor Cyan
& bin\fontforge -script (Join-Path $PSScriptRoot "export_tempora_unicode.py")
if ($LASTEXITCODE -ne 0) { throw "export_tempora_unicode.py failed." }

Write-Host "=== 2. Building normalized T2AEXT encoding for Unicode glyph names ===" -ForegroundColor Cyan
$t2aEncPath = (& kpsewhich t2a.enc).Trim()
if (-not $t2aEncPath -or -not (Test-Path $t2aEncPath)) {
    throw "Could not locate t2a.enc via kpsewhich."
}
& python (Join-Path $PSScriptRoot "build_enc.py") "$t2aEncPath"
if ($LASTEXITCODE -ne 0) { throw "build_enc.py failed." }

# Convert all afii10xxx names in t2aext.enc to uni04xx to match export_tempora_unicode.py
& python (Join-Path $PSScriptRoot "normalize_afm.py") `
    (Join-Path $PSScriptRoot "t2aext.enc") `
    (Join-Path $PSScriptRoot "drinov19-m-n.afm") `
    (Join-Path $PSScriptRoot "t2aext.enc")
if ($LASTEXITCODE -ne 0) { throw "normalize_afm.py failed." }

Write-Host "=== 3. Compiling native T2AEXT TFMs and t2aext.map ===" -ForegroundColor Cyan
$Fonts = @(
    @{ style = "m-n";   ps = "Drinov19-Regular" },
    @{ style = "bx-n";  ps = "Drinov19-Bold" },
    @{ style = "m-it";  ps = "Drinov19-Italic" },
    @{ style = "bx-it"; ps = "Drinov19-BoldItalic" }
)

$encPath = Join-Path $PSScriptRoot "t2aext.enc"
$mapLines = @()

foreach ($f in $Fonts) {
    $style   = $f.style
    $tfmName = "t2aext-$style"
    $afmPath = Join-Path $PSScriptRoot "drinov19-$style.afm"
    $pfbName = "drinov19-$style.pfb"

    Remove-Item (Join-Path $PSScriptRoot "$tfmName.tfm") -Force -ErrorAction SilentlyContinue
    & python (Join-Path $PSScriptRoot "afm_to_pl.py") "$afmPath" "$encPath" (Join-Path $PSScriptRoot "$tfmName.pl")
    if ($LASTEXITCODE -ne 0) { throw "afm_to_pl.py failed for $tfmName" }

    & pltotf (Join-Path $PSScriptRoot "$tfmName.pl") (Join-Path $PSScriptRoot "$tfmName.tfm") | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "pltotf failed for $tfmName" }
    Remove-Item (Join-Path $PSScriptRoot "$tfmName.pl") -Force -ErrorAction SilentlyContinue

    $mapLines += "$tfmName $($f.ps) <t2aext.enc <$pfbName"
}
Set-Content -Path (Join-Path $PSScriptRoot "t2aext.map") -Value $mapLines -Encoding ASCII

Write-Host "=== 4. Building typewriter virtual fonts (t2aext-tt-m-n, t2aext-tt-m-it) ===" -ForegroundColor Cyan
$TtStyles = @(
    @{ name = "tt-m-n";  base = "latt1000"; latin = "ectt1000"; drinov = "t2aext-m-n" },
    @{ name = "tt-m-it"; base = "lait1000"; latin = "ecit1000"; drinov = "t2aext-m-it" }
)

foreach ($tt in $TtStyles) {
    $vname     = "t2aext-$($tt.name)"
    $baseTfm   = (& kpsewhich "$($tt.base).tfm").Trim()
    $latinTfm  = (& kpsewhich "$($tt.latin).tfm").Trim()
    $drinovTfm = Join-Path $PSScriptRoot "$($tt.drinov).tfm"

    & tftopl "$baseTfm" "$($tt.base).pl" | Out-Null
    & tftopl "$latinTfm" "$($tt.latin).pl" | Out-Null
    & tftopl "$drinovTfm" "$($tt.drinov).pl" | Out-Null

    & python (Join-Path $PSScriptRoot "build_tt_vpl.py") "$($tt.base)" "$($tt.latin)" "$($tt.drinov)" "$vname"
    if ($LASTEXITCODE -ne 0) { throw "build_tt_vpl.py failed for $vname" }

    & vptovf "$vname.vpl" "$vname.vf" "$vname.tfm"
    if ($LASTEXITCODE -ne 0) { throw "vptovf failed for $vname" }

    Remove-Item "$($tt.base).pl", "$($tt.latin).pl", "$($tt.drinov).pl", "$vname.vpl" -Force -ErrorAction SilentlyContinue
}

Write-Host "=== 5. Generating t2aextenc.def and t2aextcmr.fd ===" -ForegroundColor Cyan
$t2aDefPath = (& kpsewhich t2aenc.def).Trim()
if (-not $t2aDefPath -or -not (Test-Path $t2aDefPath)) {
    throw "Could not locate t2aenc.def via kpsewhich."
}
& python (Join-Path $PSScriptRoot "build_latex_defs.py") "$t2aDefPath"
if ($LASTEXITCODE -ne 0) { throw "build_latex_defs.py failed." }

Write-Host "=== Done! Rebuilt TemporaLGCUni cleanly for T2AEXT. ===" -ForegroundColor Green

