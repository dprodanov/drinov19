import re
import sys

# Bidirectional aliases between Adobe afii10xxx names and uni04xx names used in t2a.enc
ALIASES = {
    "afii10017": "uni0410", "afii10018": "uni0411", "afii10019": "uni0412",
    "afii10020": "uni0413", "afii10021": "uni0414", "afii10022": "uni0415",
    "afii10023": "uni0401", "afii10024": "uni0416", "afii10025": "uni0417",
    "afii10026": "uni0418", "afii10027": "uni0419", "afii10028": "uni041A",
    "afii10029": "uni041B", "afii10030": "uni041C", "afii10031": "uni041D",
    "afii10032": "uni041E", "afii10033": "uni041F", "afii10034": "uni0420",
    "afii10035": "uni0421", "afii10036": "uni0422", "afii10037": "uni0423",
    "afii10038": "uni0424", "afii10039": "uni0425", "afii10040": "uni0426",
    "afii10041": "uni0427", "afii10042": "uni0428", "afii10043": "uni0429",
    "afii10044": "uni042A", "afii10045": "uni042B", "afii10046": "uni042C",
    "afii10047": "uni042D", "afii10048": "uni042E", "afii10049": "uni042F",
    "afii10055": "uni0406", "afii10103": "uni0456",
    "afii10065": "uni0430", "afii10066": "uni0431", "afii10067": "uni0432",
    "afii10068": "uni0433", "afii10069": "uni0434", "afii10070": "uni0435",
    "afii10071": "uni0451", "afii10072": "uni0436", "afii10073": "uni0437",
    "afii10074": "uni0438", "afii10075": "uni0439", "afii10076": "uni043A",
    "afii10077": "uni043B", "afii10078": "uni043C", "afii10079": "uni043D",
    "afii10080": "uni043E", "afii10081": "uni043F", "afii10082": "uni0440",
    "afii10083": "uni0441", "afii10084": "uni0442", "afii10085": "uni0443",
    "afii10086": "uni0444", "afii10087": "uni0445", "afii10088": "uni0446",
    "afii10089": "uni0447", "afii10090": "uni0448", "afii10091": "uni0449",
    "afii10092": "uni044A", "afii10093": "uni044B", "afii10094": "uni044C",
    "afii10095": "uni044D", "afii10096": "uni044E", "afii10097": "uni044F",
        "afii10146": "uni0462", "afii10194": "uni0463",
    "afii10147": "uni0472", "afii10195": "uni0473",
    "afii10148": "uni0474", "afii10196": "uni0475",
    "afii10050": "uni0490", "afii10098": "uni0491",
    "afii10051": "uni0402", "afii10099": "uni0452",
    "afii10052": "uni0403", "afii10100": "uni0453",
    "afii10053": "uni0404", "afii10101": "uni0454",
    "afii10054": "uni0405", "afii10102": "uni0455",
    "afii10056": "uni0407", "afii10104": "uni0457",
    "afii10057": "uni0408", "afii10105": "uni0458",
    "afii10058": "uni0409", "afii10106": "uni0459",
    "afii10059": "uni040A", "afii10107": "uni045A",
    "afii10060": "uni040B", "afii10108": "uni045B",
    "afii10061": "uni040C", "afii10109": "uni045C",
    "afii10062": "uni040E", "afii10110": "uni045E",
    "afii10145": "uni040F", "afii10193": "uni045F",
    "afii61352": "uni2116",
}
REV_ALIASES = {v: k for k, v in ALIASES.items()}


def main():
    enc_path, afm_path, out_enc_path = sys.argv[1:4]

    with open(afm_path, "r", encoding="latin1") as f:
        afm_text = f.read()

    afm_glyphs = set(re.findall(r";\s*N\s+(\S+)\s*;", afm_text))

    with open(enc_path, "r", encoding="latin1") as f:
        enc_text = f.read()

    def replace_name(m):
        name = m.group(1)
        if name == ".notdef" or name in afm_glyphs:
            return f"/{name}"
        if name in ALIASES and ALIASES[name] in afm_glyphs:
            return f"/{ALIASES[name]}"
        if name in REV_ALIASES and REV_ALIASES[name] in afm_glyphs:
            return f"/{REV_ALIASES[name]}"
        return f"/{name}"

    fixed_enc = re.sub(r"/([A-Za-z0-9._-]+)", replace_name, enc_text)
    with open(out_enc_path, "w", encoding="latin1") as f:
        f.write(fixed_enc)


if __name__ == "__main__":
    main()
