import sys


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python build_latex_defs.py <t2aenc_def_path>")

    t2aenc_path = sys.argv[1]

    with open(t2aenc_path, "r", encoding="latin1") as f:
        def_txt = f.read()

    def_txt = def_txt.replace("{T2A}", "{T2AEXT}").replace("[T2A]", "[T2AEXT]")
    def_txt = def_txt.replace(r"\endinput", "")

    addition = r"""
\DeclareTextSymbol{\CYRYAT}{T2AEXT}{'232}
\DeclareTextSymbol{\cyryat}{T2AEXT}{'272}
\DeclareTextSymbol{\CYRBYUS}{T2AEXT}{'201}
\DeclareTextSymbol{\cyrbyus}{T2AEXT}{'241}
\DeclareTextSymbol{\CYRIBYUS}{T2AEXT}{'211}
\DeclareTextSymbol{\cyribyus}{T2AEXT}{'251}
\input{t2aenc.dfu}
\DeclareUnicodeCharacter{0462}{\CYRYAT}
\DeclareUnicodeCharacter{0463}{\cyryat}
\DeclareUnicodeCharacter{046A}{\CYRBYUS}
\DeclareUnicodeCharacter{046B}{\cyrbyus}
\DeclareUnicodeCharacter{046C}{\CYRIBYUS}
\DeclareUnicodeCharacter{046D}{\cyribyus}
\endinput
"""

    with open("t2aextenc.def", "w", encoding="latin1") as f:
        f.write(def_txt.rstrip() + "\n" + addition.lstrip())

    fd_content = """\\ProvidesFile{t2aextcmr.fd}[2026/01/01 T2AEXT Tempora Roman]
\\DeclareFontFamily{T2AEXT}{cmr}{}
\\DeclareFontShape{T2AEXT}{cmr}{m}{n}{<-> t2aext-m-n}{}
\\DeclareFontShape{T2AEXT}{cmr}{bx}{n}{<-> t2aext-bx-n}{}
\\DeclareFontShape{T2AEXT}{cmr}{b}{n}{<-> ssub * cmr/bx/n}{}
\\DeclareFontShape{T2AEXT}{cmr}{m}{it}{<-> t2aext-m-it}{}
\\DeclareFontShape{T2AEXT}{cmr}{m}{sl}{<-> ssub * cmr/m/it}{}
\\DeclareFontShape{T2AEXT}{cmr}{bx}{it}{<-> t2aext-bx-it}{}
\\DeclareFontShape{T2AEXT}{cmr}{bx}{sl}{<-> ssub * cmr/bx/it}{}
\\DeclareFontShape{T2AEXT}{cmr}{b}{it}{<-> ssub * cmr/bx/it}{}
\\endinput
"""

    with open("t2aextcmr.fd", "w", encoding="ascii") as f:
        f.write(fd_content)


if __name__ == "__main__":
    main()