import re
import sys
from build_vpl import (
    add_drinov_ligatures,
    extract_all_characters,
    format_char_token,
    inject_map_selectfont,
    remove_character_block,
)


def main():
    base_name, latin_name, drinov_name, vname = sys.argv[1:5]

    with open(f"{base_name}.pl", "r", encoding="latin1") as f:
        base_pl = f.read()
    with open(f"{latin_name}.pl", "r", encoding="latin1") as f:
        latin_pl = f.read()
    with open(f"{drinov_name}.pl", "r", encoding="latin1") as f:
        drinov_pl = f.read()

    ds = re.search(r"DESIGNSIZE R ([0-9.]+)", base_pl)
    design_size = ds.group(1) if ds else "10.0"
    b_cs = re.search(r"CHECKSUM O ([0-7]+)", base_pl)
    l_cs = re.search(r"CHECKSUM O ([0-7]+)", latin_pl)
    d_cs = re.search(r"CHECKSUM O ([0-7]+)", drinov_pl)

    base_pl = re.sub(
        r"CODINGSCHEME [^)]+",
        "CODINGSCHEME EXTENDED CYRILLIC TYPEWRITER - T2AEXT",
        base_pl,
        count=1,
    )

    mapfonts = (
        f"(MAPFONT D 0 (FONTNAME {base_name}) (FONTCHECKSUM O {b_cs.group(1) if b_cs else '0'}) (FONTDSIZE R {design_size}))\n"
        f"(MAPFONT D 1 (FONTNAME {drinov_name}) (FONTCHECKSUM O {d_cs.group(1) if d_cs else '0'}) (FONTDSIZE R {design_size}))\n"
        f"(MAPFONT D 2 (FONTNAME {latin_name}) (FONTCHECKSUM O {l_cs.group(1) if l_cs else '0'}) (FONTDSIZE R {design_size}))\n"
    )
    ins = base_pl.find("(FONTDIMEN")
    base_pl = base_pl[:ins] + mapfonts + base_pl[ins:]

    # ASCII 0x21..0x7E from ectt1000 / ecit1000 (MAPFONT D 2)
    latin_chars = extract_all_characters(latin_pl)
    new_blocks = []
    for code in range(0x21, 0x7F):
        if code in latin_chars:
            base_pl = remove_character_block(base_pl, code)
            tok = format_char_token(code)
            lines = latin_chars[code].splitlines()
            lines[0] = f"(CHARACTER {tok}"
            blk = inject_map_selectfont("\n".join(lines), 2, tok)
            new_blocks.append(blk)

    # 6 Drinov slots from t2aext-m-n / t2aext-m-it (MAPFONT D 1)
    drinov_chars = extract_all_characters(drinov_pl)
    for slot in (0o211, 0o251, 0o201, 0o241, 0o232, 0o272):
        if slot in drinov_chars:
            base_pl = remove_character_block(base_pl, slot)
            lines = drinov_chars[slot].splitlines()
            lines[0] = f"(CHARACTER O {slot:03o}"
            blk = inject_map_selectfont("\n".join(lines), 1, f"O {slot:03o}")
            new_blocks.append(blk)

    base_pl = add_drinov_ligatures(base_pl)
    base_pl = base_pl.rstrip() + "\n" + "\n".join(new_blocks) + "\n"
    base_pl = re.sub(
        r"(CHAR(?:WD|HT|DP)) R ([0-9.]+)",
        lambda m: f"{m.group(1)} R {float(m.group(2)):.3f}",
        base_pl,
    )

    with open(f"{vname}.vpl", "w", encoding="latin1") as f:
        f.write(base_pl)


if __name__ == "__main__":
    main()
