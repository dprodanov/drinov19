# drinov19 -- 19th-Century Bulgarian Orthography for pdfLaTeX

Version 1.0 (2026/12/07)

## Overview

The `drinov19` package provides native `pdfLaTeX` support for 19th-century
Bulgarian orthography (Drinov / Revival spelling, *Дриновски правопис*),
including **Ѣ, ѣ, Ѫ, ѫ, Ѭ, ѭ**, **І, і**, **Ѳ, ѳ**, and **Ѵ, ѵ**, using an
extended `T2A` font encoding (`T2AEXT`) built on top of the Tempora font
family.

Typing `іѫ` or `ІѪ` automatically ligates into `ѭ` and `Ѭ` at the TFM
level (just like Latin `fi`). Use `і{}ѫ` to suppress the ligature.

## Usage

~~~latex
\documentclass{article}
\usepackage[utf8]{inputenc}
\usepackage[bulgarian]{babel}
\usepackage{drinov19}

\begin{document}
Сѫдъ, сѫдіѫ, ІѪгълъ, вѣра, снѣгъ, пѣсень, тѣхнитѣ.
\end{document}
~~~

## License

* LaTeX macros, encoding definitions, metrics, and build scripts:
  LaTeX Project Public License (LPPL) 1.3c or later.
* Embedded Type 1 glyphs derived from Tempora LGC Unicode:
  SIL Open Font License (OFL) 1.1.