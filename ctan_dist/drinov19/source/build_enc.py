import re
import sys

t2a_enc_path = sys.argv[1]
with open(t2a_enc_path, "r", encoding="latin1") as f:
    raw = f.read()

no_comments = re.sub(r"%.*", "", raw)
all_names = re.findall(r"/([A-Za-z0-9._-]+)", no_comments)

slots = all_names[1:257]
assert len(slots) == 256, f"Expected 256 slots, got {len(slots)}"

# 19th-century Bulgarian Drinov & Church Slavonic heritage slots in T2AEXT
slots[0o201] = "uni046A"  # Ѫ (Big Yus)
slots[0o241] = "uni046B"  # ѫ
slots[0o211] = "uni046C"  # Ѭ (Iotified Big Yus)
slots[0o251] = "uni046D"  # ѭ
slots[0o232] = "uni0462"  # Ѣ (Yat)
slots[0o272] = "uni0463"  # ѣ
slots[0o220] = "uni0472"  # Ѳ (Fita)
slots[0o260] = "uni0473"  # ѳ
slots[0o223] = "uni0474"  # Ѵ (Izhitsa)
slots[0o263] = "uni0475"  # ѵ

lines = ["/T2AEXTEncoding ["]
for i in range(0, 256, 8):
    chunk = " ".join(f"/{name}" for name in slots[i:i+8])
    lines.append(f"  {chunk}")
lines.append("] def")

with open("t2aext.enc", "w", encoding="latin1") as f:
    f.write("\n".join(lines) + "\n")

print("Wrote 256-slot t2aext.enc with Yat, Big Yus, Iotified Big Yus, Fita, and Izhitsa.")
