import glob
import os
import fontforge

STYLES = [
    ("m-n",   "TemporaLGCUni-Regular",    "Drinov19-Regular"),
    ("bx-n",  "TemporaLGCUni-Bold",       "Drinov19-Bold"),
    ("m-it",  "TemporaLGCUni-Italic",     "Drinov19-Italic"),
    ("bx-it", "TemporaLGCUni-BoldItalic", "Drinov19-BoldItalic"),
]

for style, src_stem, ps_name in STYLES:
    matches = glob.glob(f"{src_stem}.otf") + glob.glob(f"{src_stem}.ttf")
    if not matches:
        raise FileNotFoundError(f"Missing Unicode source font: {src_stem}.otf or {src_stem}.ttf")
    src_file = matches[0]

    font = fontforge.open(src_file)
    font.encoding = "UnicodeFull"
    font.fontname = ps_name
    font.familyname = "Drinov19"
    font.fullname = ps_name

    for g in font.glyphs():
        if 0x0021 <= g.unicode <= 0x007E:
            g.glyphname = fontforge.nameFromUnicode(g.unicode)
        elif 0x0400 <= g.unicode <= 0x04FF:
            g.glyphname = f"uni{g.unicode:04X}"

    out_pfb = f"drinov19-{style}.pfb"
    font.generate(out_pfb, flags=("afm",))
    font.close()
    print(f"Exported clean {out_pfb} and drinov19-{style}.afm from {src_file}")
