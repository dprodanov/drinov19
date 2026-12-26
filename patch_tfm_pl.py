import re
import sys


def main():
    pl_path = sys.argv[1]
    with open(pl_path, "r", encoding="latin1") as f:
        pl = f.read()

    pl = re.sub(
        r"CODINGSCHEME [^)]+",
        "CODINGSCHEME EXTENDED CYRILLIC TEXT - T2AEXT",
        pl,
        count=1,
    )

    lig_idx = pl.find("(LIGTABLE")
    if lig_idx == -1:
        insert_pos = pl.find("(CHARACTER ")
        pl = pl[:insert_pos] + "(LIGTABLE\n   )\n" + pl[insert_pos:]
        lig_idx = pl.find("(LIGTABLE")

    depth = 0
    j = lig_idx
    n = len(pl)
    while j < n:
        if pl[j] == "(":
            depth += 1
        elif pl[j] == ")":
            depth -= 1
            if depth == 0:
                j += 1
                break
        j += 1

    lig_body = pl[lig_idx:j]

    # Add I + Ѫ -> Ѭ ('111 + '201 -> '211) and i + ѫ -> ѭ ('151 + '241 -> '251)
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

    pl = pl[:lig_idx] + lig_body + pl[j:]

    # Round all metric values to 3 decimals (1000 UPM)
    pl = re.sub(
        r"(CHAR(?:WD|HT|DP)) R ([0-9.]+)",
        lambda m: f"{m.group(1)} R {float(m.group(2)):.3f}",
        pl,
    )

    with open(pl_path, "w", encoding="latin1") as f:
        f.write(pl)


if __name__ == "__main__":
    main()