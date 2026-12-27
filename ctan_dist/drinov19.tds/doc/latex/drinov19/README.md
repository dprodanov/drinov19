# drinov19 — 19th-Century Bulgarian (Drinov) Orthography for pdfLaTeX

`drinov19` defines the 8-bit `T2AEXT` font encoding (extending `T2A`) and provides
clean Type 1 fonts derived from **Tempora LGC Unicode** (by Andrey V. Panov and
Michael Sharpe) to typeset pre-1945 Bulgarian texts in the Drinov orthography
(*Дриновски правопис*) under `pdfLaTeX`.

## Supported Heritage Characters (`T2AEXT` Slots)

- **Big Yus** (`Ѫ`, `ѫ`, `U+046A`, `U+046B`): octal `'201`, `'241`
- **Iotified Big Yus** (`Ѭ`, `ѭ`, `U+046C`, `U+046D`): octal `'211`, `'251`
- **Yat** (`Ѣ`, `ѣ`, `U+0462`, `U+0463`): octal `'232`, `'272`
- **Fita** (`Ѳ`, `ѳ`, `U+0472`, `U+0473`): octal `'220`, `'260`
- **Izhitsa** (`Ѵ`, `ѵ`, `U+0474`, `U+0475`): octal `'223`, `'263`
- **Decimal I** (`І`, `і`, `U+0406`, `U+0456`): octal `'111`, `'151` (inherited from `T2A`)

Automatic TFM-level ligatures convert `І + Ѫ -> Ѭ` and `і + ѫ -> ѭ` across Regular,
Bold, Italic, BoldItalic, and Typewriter styles (suppressible via `і{}ѫ`).

## Directory Layout

- `doc/`: User documentation (`drinov19-doc.pdf` and `drinov19-doc.tex`)
- `tex/`: LaTeX package and encoding/font definition files
- `fonts/`: Type 1 fonts (`.pfb`, `.afm`), metrics (`.tfm`, `.vf`), `t2aext.enc`, `t2aext.map`
- `source/`: FontForge/Python build scripts used to generate the fonts and metrics

## License

- LaTeX macro, encoding, and metric files: LaTeX Project Public License (LPPL) v1.3c or later.
- Bundled Type 1 fonts (`drinov19-*.pfb`, derived from Tempora LGC Unicode): SIL Open Font License (OFL) v1.1.
