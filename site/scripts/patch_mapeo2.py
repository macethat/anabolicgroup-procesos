import csv
import io
import os
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

BASE = r"C:\anabolicgroup\fotos-productos"
MAPEO = os.path.join(BASE, "editadas", "mapeo.csv")
IDX = os.path.join(BASE, "indice.csv")

FIX = {
    "Gemini_Generated_Image_qrq3ltqrq3ltqrq3.jpeg": ("XTL-VOL-024", "XTLABS",
                                                     "Triple XXX 200 mg Tritrenbolona"),
    "Gemini_Generated_Image_pj88g9pj88g9pj88.jpeg": ("XTL-DEF-020", "XTLABS",
                                                     "Razor 200 mg"),
}

rows = list(csv.DictReader(io.open(MAPEO, encoding="utf-8-sig")))
for r in rows:
    if r["archivo"] in FIX:
        codigo, marca, producto = FIX[r["archivo"]]
        print("corrige:", r["archivo"], r["codigo"], "->", codigo, producto)
        r["codigo"], r["marca"], r["producto"] = codigo, marca, producto
        r["confianza"] = "Manual"
        r["segunda"] = "reasignado a mano"

with io.open(MAPEO, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

idx = list(csv.DictReader(io.open(IDX, encoding="utf-8-sig")))
codes = [r["codigo"] for r in rows]
dup = {c: n for c, n in Counter(codes).items() if n > 1}
dup_files = [r["archivo"] for r in rows if dup.get(r["codigo"])]
faltan = [r for r in idx if r["codigo"] not in set(codes)]

print("\nmapeadas:", len(rows), "| codigos distintos:", len(set(codes)))
print("duplicados:", dup or "ninguno")
for f in dup_files:
    print("   archivo en grupo duplicado:", f)
print("sin imagen:", len(faltan))
for r in faltan:
    print("  -", r["codigo"], r["marca"], "|", r["producto"])
print("confianza:", Counter(r["confianza"] for r in rows))
