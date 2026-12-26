import re
import sys


def parse_char_code(header_token: str) -> int:
    parts = header_token.strip().split()
    kind, val = parts[0], parts[1]
    if kind == "C":
        return ord(val)
    if kind == "O":
        return int(val, 8)
    if kind == "D":
        return int(val, 10)
    if kind == "H":
        return int(val, 16)
    raise ValueError(f"Unknown CHARACTER code format: {header_token}")


def format_char_token(code: int) -> str:
    if 33 <= code <= 126 and chr(code) not in ("(", ")"):
        return f"C {chr(code)}"
    return f"O {code:03o}"


def extract_all_characters(pl_text: str) -> dict:
    chars = {}
    i = 0
    n = len(pl_text)
    while True:
        idx = pl_text.find("(CHARACTER ", i)
        if idx == -1:
            break
        depth = 0
        j = idx
        while j < n:
            if pl_text[j] == "(":
                depth += 1
            elif pl_text[j] == ")":
                depth -= 1
                if depth == 0:
                    j += 1
                    break
            j += 1
        block = pl_text[idx:j]
        first_line = block.splitlines()[0]
        parts = first_line.lstrip("(").split()
        if len(parts) >= 3:
            code = parse_char_code(f"{parts[1]} {parts[2]}")
            chars[code] = block
        i = j
    return chars


def remove_character_block(pl_text: str, code: int) -> str:
    i = 0
    n = len(pl_text)
    while True:
        idx = pl_text.find("(CHARACTER ", i)
        if idx == -1:
            break
        depth = 0
        j = idx
        while j < n:
            if pl_text[j] == "(":
                depth += 1
            elif pl_text[j] == ")":
                depth -= 1
                if depth == 0:
                    j += 1
                    break
            j += 1
        block = pl_text[idx:j]
        first_line = block.splitlines()[0]
        parts = first_line.lstrip("(").split()
        if len(parts) >= 3 and parse_char_code(f"{parts[1]} {parts[2]}") == code:
            pl_text = pl_text[:idx] + pl_text[j:]
            n = len(pl_text)
            i = idx
            continue
        i = j
    return pl_text


def inject_map_selectfont(block: str, font_num: int, target_token: str) -> str:
    map_cmd = (
        f"\n   (MAP\n"
        f"      (SELECTFONT D {font_num})\n"
        f"      (SETCHAR {target_token})\n"
        f"      )\n"
        f"   )"
    )
    return block[:-1].rstrip() + map_cmd


def extract_ligtable(pl_text: str) -> str:
    idx = pl_text.find("(LIGTABLE")
    if idx == -1:
        return ""
    depth = 0
    j = idx
    n = len(pl_text)
    while j < n:
        if pl_text[j] == "(":
            depth += 1
        elif pl_text[j] == ")":
            depth -= 1
            if depth == 0:
                j += 1
                break
        j += 1
    return pl_text[idx:j]


def strip_ascii_labels_from_ligtable(lig_body: str) -> str:
    """Remove existing ASCII (0x21..0x7E) LABEL blocks from base LIGTABLE so there are no duplicate LABELs."""
    lines = lig_body.splitlines()
    out = [lines[0]]  # (LIGTABLE
    block = []
    in_block = False

    def flush_block(blk):
        labels = []
        body = []
        for l in blk:
            st = l.strip()
            if st.startswith("(LABEL "):
                inner = st[7:-1].strip()
                parts = inner.split()
                if len(parts) == 2:
                    c = parse_char_code(inner)
                    if not (0x21 <= c <= 0x7E):
                        labels.append(l)
            elif st != "(STOP)":
                body.append(l)
        if labels and body:
            out.extend(labels)
            out.extend(body)
            out.append("   (STOP)")

    for line in lines[1:-1]:
        st = line.strip()
        if st.startswith("(LABEL "):
            if not in_block:
                in_block = True
                block = [line]
            else:
                block.append(line)
        elif st == "(STOP)":
            if in_block:
                flush_block(block)
                block = []
                in_block = False
        else:
            if in_block:
                block.append(line)
            else:
                out.append(line)
    if in_block and block:
        flush_block(block)
    out.append(lines[-1])  # )
    return "\n".join(out)


def extract_latin_kerns(latin_pl: str) -> str:
    """Collect ASCII (0x21..0x7E) kerning pairs from T1 LIGTABLE, deduplicated by LABEL."""
    lig_block = extract_ligtable(latin_pl)
    if not lig_block:
        return ""
    kerns_by_code = {}
    active_codes = []
    in_krn_tail = False
    for line in lig_block.splitlines():
        s = line.strip()
        if s.startswith("(LABEL "):
            if in_krn_tail:
                active_codes = []
                in_krn_tail = False
            inner = s[7:-1].strip()
            parts = inner.split()
            if len(parts) == 2:
                code = parse_char_code(inner)
                if 0x21 <= code <= 0x7E:
                    active_codes.append(code)
                    kerns_by_code.setdefault(code, [])
        elif s == "(STOP)":
            active_codes = []
            in_krn_tail = False
        elif s.startswith("(KRN "):
            in_krn_tail = True
            inner = s[5:-1].strip()
            parts = inner.split()
            if len(parts) == 4 and parts[2] == "R" and active_codes:
                target = parse_char_code(f"{parts[0]} {parts[1]}")
                if 0x21 <= target <= 0x7E:
                    krn_str = f"   (KRN {format_char_token(target)} R {float(parts[3]):.3f})"
                    for c in active_codes:
                        if krn_str not in kerns_by_code[c]:
                            kerns_by_code[c].append(krn_str)

    out_lines = []
    for code in sorted(kerns_by_code):
        if kerns_by_code[code]:
            out_lines.append(f"   (LABEL {format_char_token(code)})")
            out_lines.extend(kerns_by_code[code])
            out_lines.append("   (STOP)")
    return "\n".join(out_lines)


def add_drinov_ligatures(pl_text: str) -> str:
    lig_idx = pl_text.find("(LIGTABLE")
    if lig_idx == -1:
        insert_pos = pl_text.find("(CHARACTER ")
        pl_text = pl_text[:insert_pos] + "(LIGTABLE\n   )\n" + pl_text[insert_pos:]
        lig_idx = pl_text.find("(LIGTABLE")

    depth = 0
    j = lig_idx
    n = len(pl_text)
    while j < n:
        if pl_text[j] == "(":
            depth += 1
        elif pl_text[j] == ")":
            depth -= 1
            if depth == 0:
                j += 1
                break
        j += 1

    lig_body = pl_text[lig_idx:j]

    for candidates, slot_oct, yus_oct, iyus_oct in [
        (["(LABEL C I)", "(LABEL O 111)", "(LABEL D 73)"], "111", "201", "211"),
        (["(LABEL C i)", "(LABEL O 151)", "(LABEL D 105)"], "151", "241", "251"),
    ]:
        inserted = False
        for cand in candidates:
            pos = lig_body.find(cand)
            if pos != -1:
                end_pos = pos + len(cand)
                lig_body = (
                    lig_body[:end_pos]
                    + f"\n   (LIG O {yus_oct} O {iyus_oct})"
                    + lig_body[end_pos:]
                )
                inserted = True
                break
        if not inserted:
            new_lbl = (
                f"\n   (LABEL O {slot_oct})\n"
                f"   (LIG O {yus_oct} O {iyus_oct})\n"
                f"   (STOP)"
            )
            lig_body = lig_body[:-1].rstrip() + new_lbl + "\n   )"

    return pl_text[:lig_idx] + lig_body + pl_text[j:]


def main():
    sname, base_name, donor_name, vname, latin_name = sys.argv[1:6]

    with open(f"{base_name}.pl", "r", encoding="latin1") as f:
        base_pl = f.read()
    with open(f"{latin_name}.pl", "r", encoding="latin1") as f:
        latin_pl = f.read()
    with open(f"{donor_name}.pl", "r", encoding="latin1") as f:
        donor_pl = f.read()

    ds_match = re.search(r"DESIGNSIZE R ([0-9.]+)", base_pl)
    design_size = ds_match.group(1) if ds_match else "10.0"

    base_cs = re.search(r"CHECKSUM O ([0-7]+)", base_pl)
    latin_cs = re.search(r"CHECKSUM O ([0-7]+)", latin_pl)
    donor_cs = re.search(r"CHECKSUM O ([0-7]+)", donor_pl)

    base_pl = re.sub(
        r"CODINGSCHEME [^)]+",
        "CODINGSCHEME EXTENDED CYRILLIC TEXT - T2AEXT",
        base_pl,
        count=1,
    )

    mapfonts = (
        f"(MAPFONT D 0\n"
        f"   (FONTNAME {base_name})\n"
        f"   (FONTCHECKSUM O {base_cs.group(1) if base_cs else '0'})\n"
        f"   (FONTDSIZE R {design_size})\n"
        f"   )\n"
        f"(MAPFONT D 1\n"
        f"   (FONTNAME {donor_name})\n"
        f"   (FONTCHECKSUM O {donor_cs.group(1) if donor_cs else '0'})\n"
        f"   (FONTDSIZE R {design_size})\n"
        f"   )\n"
        f"(MAPFONT D 2\n"
        f"   (FONTNAME {latin_name})\n"
        f"   (FONTCHECKSUM O {latin_cs.group(1) if latin_cs else '0'})\n"
        f"   (FONTDSIZE R {design_size})\n"
        f"   )\n"
    )

    insert_idx = base_pl.find("(FONTDIMEN")
    base_pl = base_pl[:insert_idx] + mapfonts + base_pl[insert_idx:]

    sp_match = re.search(r"SPACE R ([0-9.]+)", latin_pl)
    if sp_match:
        base_pl = re.sub(
            r"SPACE R [0-9.]+", f"SPACE R {sp_match.group(1)}", base_pl, count=1
        )

    latin_chars = extract_all_characters(latin_pl)
    latin_blocks = []
    for code in range(0x21, 0x7F):
        if code in latin_chars:
            base_pl = remove_character_block(base_pl, code)
            blk = latin_chars[code]
            tok = format_char_token(code)
            lines = blk.splitlines()
            lines[0] = f"(CHARACTER {tok}"
            blk = "\n".join(lines)
            blk = inject_map_selectfont(blk, 2, tok)
            latin_blocks.append(blk)

    latin_kerns = extract_latin_kerns(latin_pl)
    if latin_kerns:
        lig_idx = base_pl.find("(LIGTABLE")
        if lig_idx != -1:
            depth = 0
            j = lig_idx
            while j < len(base_pl):
                if base_pl[j] == "(":
                    depth += 1
                elif base_pl[j] == ")":
                    depth -= 1
                    if depth == 0:
                        j += 1
                        break
                j += 1
            lig_body = base_pl[lig_idx:j]
            lig_body = strip_ascii_labels_from_ligtable(lig_body)
            lig_body = lig_body[:-1].rstrip() + "\n" + latin_kerns + "\n   )"
            base_pl = base_pl[:lig_idx] + lig_body + base_pl[j:]

    donor_chars = extract_all_characters(donor_pl)
    donor_map = {
        0o211: 0,
        0o251: 1,
        0o201: 2,
        0o241: 3,
        0o232: 4,
        0o272: 5,
    }

    donor_blocks = []
    for t2a_oct, donor_slot in donor_map.items():
        base_pl = remove_character_block(base_pl, t2a_oct)
        blk = donor_chars[donor_slot]
        lines = blk.splitlines()
        lines[0] = f"(CHARACTER O {t2a_oct:03o}"
        blk = "\n".join(lines)
        blk = inject_map_selectfont(blk, 1, f"O {donor_slot:03o}")
        donor_blocks.append(blk)

    base_pl = add_drinov_ligatures(base_pl)

    all_new_blocks = "\n".join(latin_blocks + donor_blocks) + "\n"
    base_pl = base_pl.rstrip() + "\n" + all_new_blocks

    base_pl = re.sub(
        r"(CHAR(?:WD|HT|DP)) R ([0-9.]+)",
        lambda m: f"{m.group(1)} R {float(m.group(2)):.3f}",
        base_pl,
    )

    with open(f"{vname}.vpl", "w", encoding="latin1") as f:
        f.write(base_pl)


if __name__ == "__main__":
    main()

