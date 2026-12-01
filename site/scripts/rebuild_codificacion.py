import io
import re
from collections import Counter

DOC = r"C:\anabolicgroup\CODIFICACION.md"
TABLE = r"C:\anabolicgroup\codes_table.md"

doc = io.open(DOC, encoding="utf-8").read()
head = doc.split("## Anexo")[0].rstrip()
table = io.open(TABLE, encoding="utf-8").read().strip()

fns = re.findall(r"^\| `[A-Z]+-([A-Z]{2,3})-\d+`", table, flags=re.M)
counts = Counter(fns)
total = len(fns)

for code, n in counts.items():
    head = re.sub(r"(\| `%s` \|[^|]*\|) \d+ \|" % code, r"\g<1> %d |" % n, head)
for code in ["ANT", "QUI", "FER", "ART", "DEF", "VOL", "REC", "FUE", "MET", "REP", "GH", "DER", "GEN"]:
    if code not in counts:
        head = re.sub(r"(\| `%s` \|[^|]*\|) \d+ \|" % code, r"\g<1> 0 |", head)

head = re.sub(r"Los \d+ productos existentes", f"Los {total} productos existentes", head)

io.open(DOC, "w", encoding="utf-8", newline="\n").write(
    head + f"\n\n## Anexo — Catálogo codificado ({total} productos)\n" + table + "\n")
print("total:", total)
