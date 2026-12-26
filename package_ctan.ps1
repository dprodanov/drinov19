$ErrorActionPreference = "Stop"

$pkgName = "drinov19"
$rootDir = $PSScriptRoot
$distDir = Join-Path $rootDir "ctan_dist"
$pkgDir  = Join-Path $distDir $pkgName
$tdsDir  = Join-Path $distDir "$pkgName.tds"

Write-Host "=== 1. Verifying all required build artifacts ===" -ForegroundColor Cyan
$requiredFiles = @(
    "drinov19.sty",
    "t2aextenc.def",
    "t2aextcmr.fd",
    "t2aextcmtt.fd",
    "t2aext.enc",
    "t2aext.map",
    "t2aext-m-n.tfm",
    "t2aext-bx-n.tfm",
    "t2aext-m-it.tfm",
    "t2aext-bx-it.tfm",
    "t2aext-tt-m-n.tfm",
    "t2aext-tt-m-it.tfm",
    "t2aext-tt-m-n.vf",
    "t2aext-tt-m-it.vf",
    "drinov19-m-n.pfb",
    "drinov19-bx-n.pfb",
    "drinov19-m-it.pfb",
    "drinov19-bx-it.pfb",
    "drinov19-m-n.afm",
    "drinov19-bx-n.afm",
    "drinov19-m-it.afm",
    "drinov19-bx-it.afm",
    "drinov19-doc.tex",
    "drinov19-doc.pdf"
)

foreach ($f in $requiredFiles) {
    $p = Join-Path $rootDir $f
    if (-not (Test-Path $p)) {
        throw "Missing required artifact: $f. Run build_t2aext.ps1 and compile drinov19-doc.tex first."
    }
}

if (Test-Path $distDir) {
    Remove-Item $distDir -Recurse -Force
}

Write-Host "=== 2. Assembling TDS tree ($pkgName.tds) ===" -ForegroundColor Cyan
$tdsDirs = @(
    "tex\latex\$pkgName",
    "fonts\enc\dvips\$pkgName",
    "fonts\map\dvips\$pkgName",
    "fonts\tfm\public\$pkgName",
    "fonts\vf\public\$pkgName",
    "fonts\type1\public\$pkgName",
    "fonts\afm\public\$pkgName",
    "doc\latex\$pkgName"
)

foreach ($d in $tdsDirs) {
    New-Item -ItemType Directory -Path (Join-Path $tdsDir $d) -Force | Out-Null
}

Copy-Item (Join-Path $rootDir "drinov19.sty"),
          (Join-Path $rootDir "t2aextenc.def"),
          (Join-Path $rootDir "t2aextcmr.fd"),
          (Join-Path $rootDir "t2aextcmtt.fd") `
          -Destination (Join-Path $tdsDir "tex\latex\$pkgName")

Copy-Item (Join-Path $rootDir "t2aext.enc") -Destination (Join-Path $tdsDir "fonts\enc\dvips\$pkgName")
Copy-Item (Join-Path $rootDir "t2aext.map") -Destination (Join-Path $tdsDir "fonts\map\dvips\$pkgName")
Copy-Item (Join-Path $rootDir "t2aext-*.tfm") -Destination (Join-Path $tdsDir "fonts\tfm\public\$pkgName")
Copy-Item (Join-Path $rootDir "t2aext-*.vf")  -Destination (Join-Path $tdsDir "fonts\vf\public\$pkgName")
Copy-Item (Join-Path $rootDir "drinov19-*.pfb") -Destination (Join-Path $tdsDir "fonts\type1\public\$pkgName")
Copy-Item (Join-Path $rootDir "drinov19-*.afm") -Destination (Join-Path $tdsDir "fonts\afm\public\$pkgName")
Copy-Item (Join-Path $rootDir "drinov19-doc.tex"),
          (Join-Path $rootDir "drinov19-doc.pdf") `
          -Destination (Join-Path $tdsDir "doc\latex\$pkgName")

Write-Host "=== 3. Assembling flat CTAN package directory ($pkgName/) ===" -ForegroundColor Cyan
New-Item -ItemType Directory -Path $pkgDir -Force | Out-Null

foreach ($f in $requiredFiles) {
    Copy-Item (Join-Path $rootDir $f) -Destination $pkgDir
}

@"
# drinov19 — 19th-Century Bulgarian (Drinov) Orthography for pdfLaTeX

``drinov19`` defines the 8-bit ``T2AEXT`` font encoding (extending ``T2A``) and provides
clean Type 1 fonts derived from **Tempora LGC Unicode** (by Andrey V. Panov and
Michael Sharpe) to typeset pre-1945 Bulgarian texts in the Drinov orthography
(*Дриновски правопис*) under ``pdfLaTeX``.

## Supported Heritage Characters (``T2AEXT`` Slots)

- **Big Yus** (``Ѫ``, ``ѫ``, ``U+046A``, ``U+046B``): octal ``'201``, ``'241``
- **Iotified Big Yus** (``Ѭ``, ``ѭ``, ``U+046C``, ``U+046D``): octal ``'211``, ``'251``
- **Yat** (``Ѣ``, ``ѣ``, ``U+0462``, ``U+0463``): octal ``'232``, ``'272``
- **Fita** (``Ѳ``, ``ѳ``, ``U+0472``, ``U+0473``): octal ``'220``, ``'260``
- **Izhitsa** (``Ѵ``, ``ѵ``, ``U+0474``, ``U+0475``): octal ``'223``, ``'263``
- **Decimal I** (``І``, ``і``, ``U+0406``, ``U+0456``): octal ``'111``, ``'151`` (inherited from ``T2A``)

Automatic TFM-level ligatures convert ``І + Ѫ -> Ѭ`` and ``і + ѫ -> ѭ`` across Regular,
Bold, Italic, BoldItalic, and Typewriter styles (suppressible via ``і{}ѫ``).

## Usage

```latex
\documentclass{article}
\usepackage[utf8]{inputenc}
\usepackage[bulgarian,english]{babel}
\usepackage{drinov19}
\begin{document}
Вѣра, снѣгъ, пѣсень, сѫдъ, сѫдiѫ, Ѳома, мѵро.
\end{document}
```

License
LaTeX macro, encoding, and metric files: LaTeX Project Public License (LPPL) v1.3c or later.

Bundled Type 1 fonts (drinov19-*.pfb, derived from Tempora LGC Unicode): SIL Open Font License (OFL) v1.1.
"@ | Set-Content -Path (Join-Path $pkgDir "README.md") -Encoding UTF8

@"
LaTeX Macro & Metric Files:
Copyright (c) 2026 Dimitar Prodanov
Licensed under the LaTeX Project Public License (LPPL), version 1.3c or later
(https://www.latex-project.org/lppl.txt).

Bundled Type 1 Fonts (drinov19-m-n.pfb, drinov19-bx-n.pfb, drinov19-m-it.pfb, drinov19-bx-it.pfb):
Derived from Tempora LGC Unicode (Copyright Andrey V. Panov / Michael Sharpe).
Licensed under the SIL Open Font License (OFL), version 1.1
(https://scripts.sil.org/OFL).
"@ | Set-Content -Path (Join-Path $pkgDir "LICENSE") -Encoding UTF8

Copy-Item (Join-Path $pkgDir "README.md"), (Join-Path $pkgDir "LICENSE") -Destination (Join-Path $tdsDir "doc\latex$pkgName")

Write-Host "=== 4. Creating CTAN archives (drinov19.tds.zip & drinov19.zip) ===" -ForegroundColor Cyan
$tdsZip = Join-Path $rootDir "$pkgName.tds.zip"
$ctanZip = Join-Path $rootDir "$pkgName.zip"
Remove-Item $tdsZip, $ctanZip -Force -ErrorAction SilentlyContinue

Compress-Archive -Path (Join-Path $tdsDir "") -DestinationPath $tdsZip -CompressionLevel Optimal
Copy-Item $tdsZip -Destination $distDir
Compress-Archive -Path (Join-Path $distDir "") -DestinationPath $ctanZip -CompressionLevel Optimal

Write-Host "=== Done! Created CTAN submission archive: $ctanZip ===" -ForegroundColor Green
Get-Item $ctanZip, $tdsZip | Select-Object Name, Length, LastWriteTime
