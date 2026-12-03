import csv
import io
import os
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

BASE = r"C:\anabolicgroup\fotos-productos"
MAPEO = os.path.join(BASE, "editadas", "mapeo.csv")
IDX = os.path.join(BASE, "indice.csv")

# 1) corrige el indice: Androlic cambio de nombre
idx = list(csv.DictReader(io.open(IDX, encoding="utf-8-sig")))
for r in idx:
    if r["codigo"] == "LAN-VOL-001":
        r["archivo"] = "LANDERLAN - Androlic 25 mg - Mesterolona.png"
        r["producto"] = "Androlic 25 mg - Mesterolona"
with io.open(IDX, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(idx[0].keys()))
    w.writeheader()
    w.writerows(idx)

# 2) reasigna los archivos mal emparejados
FIX = {
    "Gemini_Generated_Image_wqbh96wqbh96wqbh.jpeg": ("LAN-VOL-001", "LANDERLAN",
                                                     "Androlic 25 mg - Mesterolona"),
    "Gemini_Generated_Image_mdn44tmdn44tmdn4 (3).jpeg": ("XTL-QUI-004", "XTLABS",
                                                         "Clembutrex 40 mcg"),
    "Gemini_Generated_Image_5mzv3n5mzv3n5mzv.jpeg": ("LAN-VOL-021", "LANDERLAN",
                                                     "Testosterona Propinato 100 mg"),
}

rows = list(csv.DictReader(io.open(MAPEO, encoding="utf-8-sig")))
for r in rows:
    if r["archivo"] in FIX:
        codigo, marca, producto = FIX[r["archivo"]]
        r["codigo"], r["marca"], r["producto"] = codigo, marca, producto
        r["confianza"] = "Manual"
        r["segunda"] = "reasignado a mano"

with io.open(MAPEO, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

codes = [r["codigo"] for r in rows]
dup = {c: n for c, n in Counter(codes).items() if n > 1}
faltan = [r for r in idx if r["codigo"] not in set(codes)]
print("mapeadas:", len(rows), "| codigos distintos:", len(set(codes)))
print("duplicados:", dup or "ninguno")
print("sin imagen:", len(faltan))
for r in faltan:
    print("  -", r["codigo"], r["marca"], "|", r["producto"])
print("confianza:", Counter(r["confianza"] for r in rows))
