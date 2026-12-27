import re
import sys


def parse_enc(enc_path):
    with open(enc_path, "r", encoding="latin1") as f:
        raw = re.sub(r"%.*", "", f.read())
    tokens = re.findall(r"/([A-Za-z0-9._-]+)", raw)
    return tokens[1:257]


def parse_afm(afm_path):
    with open(afm_path, "r", encoding="latin1") as f:
        lines = f.readlines()

    glyphs = {}
    kerns = []
    italic_angle = 0.0
    cap_height = 662
    x_height = 460
    space_width = 250

    for line in lines:
        line = line.strip()
        if line.startswith("ItalicAngle "):
            italic_angle = float(line.split()[1])
        elif line.startswith("CapHeight "):
            cap_height = int(float(line.split()[1]))
        elif line.startswith("XHeight "):
            x_height = int(float(line.split()[1]))
        elif line.startswith("C "):
            m = re.match(
                r"C\s+(-?\d+)\s*;\s*WX\s+(-?\d+)\s*;\s*N\s+(\S+)\s*;\s*B\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)",
                line,
            )
            if m:
                code = int(m.group(1))
                wx = int(m.group(2))
                name = m.group(3)
                llx, lly, urx, ury = map(int, m.groups()[3:])
                # Keep the primary encoded glyph (code >= 0) if duplicate names exist
                if name not in glyphs or (glyphs[name]["code"] < 0 and code >= 0):
                    glyphs[name] = {
                        "code": code,
                        "wx": wx,
                        "llx": llx,
                        "lly": lly,
                        "urx": urx,
                        "ury": ury,
                    }
                if name == "space":
                    space_width = wx
        elif line.startswith("KPX "):
            parts = line.split()
            if len(parts) == 4:
                kerns.append((parts[1], parts[2], int(float(parts[3]))))

    return glyphs, kerns, italic_angle, cap_height, x_height, space_width


def main():
    afm_path, enc_path, out_pl = sys.argv[1:4]
    slots = parse_enc(enc_path)
    glyphs, kerns, italic_angle, cap_height, x_height, space_width = parse_afm(afm_path)

    name_to_slots = {}
    for idx, gname in enumerate(slots):
        if gname != ".notdef" and gname in glyphs:
            name_to_slots.setdefault(gname, []).append(idx)

    import math
    slant = round(-math.tan(math.radians(italic_angle)), 5) if italic_angle else 0.0

    out = [
        "(FAMILY DRINOV19)",
        "(FACE F MRR)",
        "(CODINGSCHEME EXTENDED CYRILLIC TEXT - T2AEXT)",
        "(DESIGNSIZE R 10.0)",
        "(DESIGNUNITS R 1000.0)",
        "(FONTDIMEN",
        f"   (SLANT R {slant})",
        f"   (SPACE R {space_width})",
        f"   (STRETCH R {round(space_width * 0.5)})",
        f"   (SHRINK R {round(space_width * 0.333)})",
        f"   (XHEIGHT R {x_height})",
        "   (QUAD R 1000)",
        f"   (EXTRASPACE R {round(space_width * 0.333)})",
        "   )",
    ]

    # Build ligature & kern table
    kern_map = {}
    for left, right, val in kerns:
        if left in name_to_slots and right in name_to_slots:
            for l_slot in name_to_slots[left]:
                for r_slot in name_to_slots[right]:
                    kern_map.setdefault(l_slot, []).append((r_slot, val))

    # Inject Drinov ligatures: I (0o111) + Ѫ (0o201) -> Ѭ (0o211), i (0o151) + ѫ (0o241) -> ѭ (0o251)
    lig_map = {
        0o111: [(0o201, 0o211)],
        0o151: [(0o241, 0o251)],
    }

    all_labels = sorted(set(kern_map.keys()) | set(lig_map.keys()))
    if all_labels:
        out.append("(LIGTABLE")
        for lbl in all_labels:
            out.append(f"   (LABEL O {lbl:03o})")
            for r_slot, target in lig_map.get(lbl, []):
                out.append(f"   (LIG O {r_slot:03o} O {target:03o})")
            for r_slot, val in kern_map.get(lbl, []):
                out.append(f"   (KRN O {r_slot:03o} R {val})")
            out.append("   (STOP)")
        out.append("   )")

    for idx, gname in enumerate(slots):
        if gname == ".notdef" or gname not in glyphs:
            continue
        g = glyphs[gname]
        wd = max(0, g["wx"])
        ht = max(0, g["ury"])
        dp = max(0, -g["lly"])
        out.append(f"(CHARACTER O {idx:03o}")
        out.append(f"   (CHARWD R {wd})")
        out.append(f"   (CHARHT R {ht})")
        if dp > 0:
            out.append(f"   (CHARDP R {dp})")
        out.append("   )")

    with open(out_pl, "w", encoding="latin1") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
