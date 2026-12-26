$ErrorActionPreference = "Continue"

Write-Host "=== 1. Locating FontForge or TeX AFM generator ===" -ForegroundColor Cyan

$FontForgeExe = $null
$CandidatePaths = @(
    (Get-Command "fontforge.exe" -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -ErrorAction SilentlyContinue),
    (Join-Path $PSScriptRoot "bin\fontforge.exe"),
    "C:\FontForgeBuilds\bin\fontforge.exe",
    "C:\Program Files\FontForgeBuilds\bin\fontforge.exe",
    "C:\Program Files (x86)\FontForgeBuilds\bin\fontforge.exe"
)

# Also check if convert_donor.ps1 already defines the path
$ConvertScript = Join-Path $PSScriptRoot "convert_donor.ps1"
if (Test-Path $ConvertScript) {
    $match = Select-String -Path $ConvertScript -Pattern '([A-Za-z]:\\[^"''\r\n]+fontforge\.exe)' | Select-Object -First 1
    if ($match) {
        $CandidatePaths = @($match.Matches[0].Groups[1].Value) + $CandidatePaths
    }
}

foreach ($p in $CandidatePaths) {
    if ($p -and (Test-Path $p)) {
        $FontForgeExe = $p
        break
    }
}

$Pf2AfmExe = Get-Command "pf2afm.exe" -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -ErrorAction SilentlyContinue

if ($FontForgeExe) {
    Write-Host "Found FontForge: $FontForgeExe" -ForegroundColor Green
} elseif ($Pf2AfmExe) {
    Write-Host "FontForge not found; using MiKTeX pf2afm: $Pf2AfmExe" -ForegroundColor Yellow
} else {
    Write-Warning "Could not auto-locate fontforge.exe or pf2afm.exe. Searching C:\ for fontforge.exe..."
    $found = Get-ChildItem -Path "C:\" -Filter "fontforge.exe" -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) {
        $FontForgeExe = $found.FullName
        Write-Host "Found FontForge via search: $FontForgeExe" -ForegroundColor Green
    } else {
        throw "Neither fontforge.exe nor pf2afm.exe was found on this system."
    }
}

Write-Host "=== 2. Generating .afm files for all 4 styles ===" -ForegroundColor Cyan

$Fonts = @(
    "TemporaLGCUni-Regular",
    "TemporaLGCUni-Bold",
    "TemporaLGCUni-Italic",
    "TemporaLGCUni-BoldItalic"
)

$RequiredGlyphs = @("uni046A", "uni046B", "uni046C", "uni046D", "afii10146", "afii10194")

foreach ($base in $Fonts) {
    $otfPath = Join-Path $PSScriptRoot "$base.otf"
    $pfbPath = Join-Path $PSScriptRoot "$base.pfb"
    $afmPath = Join-Path $PSScriptRoot "$base.afm"

    Remove-Item $afmPath -Force -ErrorAction SilentlyContinue

    if ($FontForgeExe -and (Test-Path $otfPath)) {
        Write-Host "  [FontForge] $base.otf -> $base.afm"
        & "$FontForgeExe" -lang=ff -c 'Open($1); Generate($2)' "$otfPath" "$afmPath" 2>$null
    } elseif ($Pf2AfmExe -and (Test-Path $pfbPath)) {
        Write-Host "  [pf2afm]    $base.pfb -> $base.afm"
        & "$Pf2AfmExe" "$pfbPath"
    } else {
        throw "Missing source font for $base (.otf or .pfb) in $PSScriptRoot"
    }

    if (-not (Test-Path $afmPath) -or ((Get-Item $afmPath).Length -eq 0)) {
        throw "Failed to generate valid $afmPath"
    }

    # Verify all 6 Drinov glyphs exist in the generated AFM
    $afmContent = Get-Content $afmPath -Raw
    $missing = @()
    foreach ($g in $RequiredGlyphs) {
        if ($afmContent -notmatch "\bN\s+$g\b") {
            $missing += $g
        }
    }
    if ($missing.Count -gt 0) {
        throw "$base.afm is missing required glyph metrics: $($missing -join ', ')"
    }
    Write-Host "    OK: Verified all 6 Drinov glyphs in $base.afm" -ForegroundColor DarkGreen
}

Write-Host "=== All 4 .afm files generated and verified successfully! ===" -ForegroundColor Green